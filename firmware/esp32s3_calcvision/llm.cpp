#include "llm.h"

#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <esp_heap_caps.h>
#include <mbedtls/base64.h>

#include "ca_roots.h"
#include "prompt.h"

namespace {

const char* ANTHROPIC_URL = "https://api.anthropic.com/v1/messages";
const char* OPENAI_URL = "https://api.openai.com/v1/chat/completions";
const char* ANTHROPIC_DEFAULT_MODEL = "claude-opus-5-5";
const char* OPENAI_DEFAULT_MODEL = "gpt-5-mini";
// Gemini: the model is part of the URL; the key goes in the x-goog-api-key header.
const char* GEMINI_URL_PREFIX = "https://generativelanguage.googleapis.com/v1beta/models/";
const char* GEMINI_DEFAULT_MODEL = "gemini-3.5-flash";
const int MAX_ATTEMPTS = 3;  // 1 try + 2 retries on HTTP 429 / 5xx (free tier is rate limited)

enum Provider { ANTHROPIC = 0, OPENAI = 1, GEMINI = 2 };

const char* defaultModel(int provider) {
  if (provider == ANTHROPIC) return ANTHROPIC_DEFAULT_MODEL;
  if (provider == OPENAI) return OPENAI_DEFAULT_MODEL;
  return GEMINI_DEFAULT_MODEL;
}

// Least thinking each Gemini family allows (same rule as vision.gemini_thinking_config).
String geminiThinking(const String& model) {
  if (model.startsWith("gemini-2")) return "{\"thinkingBudget\":0}";
  return "{\"thinkingLevel\":\"minimal\"}";
}

bool isRefusalFinish(const char* reason) {
  if (!reason) return false;
  const char* blocked[] = {"SAFETY", "RECITATION", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII",
                           "IMAGE_SAFETY"};
  for (const char* b : blocked) {
    if (strcmp(reason, b) == 0) return true;
  }
  return false;
}

const char* REFUSAL_TEXT = "ANS: could not answer this one, try another photo";

// Body = prefix + base64(jpeg) + suffix, built once in PSRAM.
char* buildBody(const uint8_t* jpeg, size_t len, const String& prefix, const String& suffix,
                size_t& outLen) {
  size_t b64Len = 0;
  mbedtls_base64_encode(nullptr, 0, &b64Len, jpeg, len);  // size query
  size_t total = prefix.length() + b64Len + suffix.length() + 1;
  char* body = static_cast<char*>(heap_caps_malloc(total, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT));
  if (!body) return nullptr;
  memcpy(body, prefix.c_str(), prefix.length());
  size_t written = 0;
  mbedtls_base64_encode(reinterpret_cast<unsigned char*>(body + prefix.length()), b64Len, &written,
                        jpeg, len);
  memcpy(body + prefix.length() + written, suffix.c_str(), suffix.length());
  outLen = prefix.length() + written + suffix.length();
  body[outLen] = 0;
  return body;
}

}  // namespace

LlmResult askVisionLlm(const uint8_t* jpeg, size_t len, int provider, const char* apiKey,
                       const char* model) {
  LlmResult r;
  uint32_t t0 = millis();
  String m = (model && *model) ? model : defaultModel(provider);

  String prefix, suffix, url;
  if (provider == ANTHROPIC) {
    // Effort "low" keeps the answer fast; "fallbacks" retries a refusal on another model.
    url = ANTHROPIC_URL;
    prefix = String("{\"model\":\"") + m +
             "\",\"max_tokens\":4000,\"output_config\":{\"effort\":\"low\"},"
             "\"fallbacks\":\"default\",\"system\":\"" + SYSTEM_PROMPT_JSON +
             "\",\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"image\",\"source\":"
             "{\"type\":\"base64\",\"media_type\":\"image/jpeg\",\"data\":\"";
    suffix = String("\"}},{\"type\":\"text\",\"text\":\"") + USER_PROMPT_JSON + "\"}]}]}";
  } else if (provider == OPENAI) {
    url = OPENAI_URL;
    prefix = String("{\"model\":\"") + m + "\",\"messages\":[{\"role\":\"system\",\"content\":\"" +
             SYSTEM_PROMPT_JSON + "\"},{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"" +
             USER_PROMPT_JSON + "\"},{\"type\":\"image_url\",\"image_url\":{\"url\":\"data:image/jpeg;base64,";
    suffix = "\"}}]}]}";
  } else {
    // Same request as vision.gemini_request: low temperature, capped output, minimal thinking.
    url = String(GEMINI_URL_PREFIX) + m + ":generateContent";
    prefix = String("{\"systemInstruction\":{\"parts\":[{\"text\":\"") + SYSTEM_PROMPT_JSON +
             "\"}]},\"contents\":[{\"role\":\"user\",\"parts\":[{\"inline_data\":"
             "{\"mime_type\":\"image/jpeg\",\"data\":\"";
    suffix = String("\"}},{\"text\":\"") + USER_PROMPT_JSON +
             "\"}]}],\"generationConfig\":{\"temperature\":0.2,\"maxOutputTokens\":1024,"
             "\"thinkingConfig\":" + geminiThinking(m) + "}}";
  }

  size_t bodyLen = 0;
  char* body = buildBody(jpeg, len, prefix, suffix, bodyLen);
  if (!body) {
    r.text = "ERROR NO MEMORY";
    return r;
  }

  WiFiClientSecure tls;
  tls.setCACert(CA_ROOTS_PEM);
  HTTPClient http;
  int code = 0;
  bool thinkingBumped = false;
  String errBody;  // a 400 body already read for the thinking-level check
  for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
    http.useHTTP10(true);  // plain (non-chunked) body for the streaming JSON parser
    http.setTimeout(90000);
    http.setConnectTimeout(10000);
    if (!http.begin(tls, url)) {
      free(body);
      r.text = "ERROR HTTPS SETUP";
      return r;
    }
    http.addHeader("content-type", "application/json");
    if (provider == ANTHROPIC) {
      http.addHeader("x-api-key", apiKey);
      http.addHeader("anthropic-version", "2023-06-01");
      http.addHeader("anthropic-beta", "server-side-fallback-2026-07-01");
    } else if (provider == OPENAI) {
      http.addHeader("authorization", String("Bearer ") + apiKey);
    } else {
      http.addHeader("x-goog-api-key", apiKey);
    }
    code = http.POST(reinterpret_cast<uint8_t*>(body), bodyLen);
    if (provider == GEMINI && code == 400 && !thinkingBumped) errBody = http.getString();
    if (errBody.indexOf("hinking level") >= 0 && !thinkingBumped) {
      // Some models reject thinkingLevel "minimal": patch it to "low" in place (the
      // padding is JSON whitespace, so the length is unchanged) and resend.
      char* p = strstr(body + bodyLen - suffix.length(), "\"minimal\"");
      if (p) {
        memcpy(p, "\"low\"    ", 9);
        thinkingBumped = true;
        errBody = "";
        http.end();
        attempt--;
        continue;
      }
    }
    bool transient = code == 429 || code >= 500;
    if (!transient || attempt == MAX_ATTEMPTS) break;
    Serial.printf("[llm] HTTP %d, retry %d\n", code, attempt);
    http.end();
    delay(2000 * attempt);
  }
  free(body);
  if (code != 200) {
    r.text = code > 0 ? String("ERROR HTTP ") + code : String("ERROR NETWORK ") + code;
    // API error JSON to the USB log only
    if (code > 0) Serial.println(errBody.length() ? errBody : http.getString());
    http.end();
    r.ms = millis() - t0;
    return r;
  }

  JsonDocument filter;
  if (provider == ANTHROPIC) {
    filter["content"][0]["type"] = true;
    filter["content"][0]["text"] = true;
    filter["stop_reason"] = true;
  } else if (provider == OPENAI) {
    filter["choices"][0]["message"]["content"] = true;
  } else {
    filter["candidates"][0]["content"]["parts"][0]["text"] = true;
    filter["candidates"][0]["content"]["parts"][0]["thought"] = true;
    filter["candidates"][0]["finishReason"] = true;
    filter["promptFeedback"]["blockReason"] = true;
  }
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, http.getStream(), DeserializationOption::Filter(filter));
  http.end();
  r.ms = millis() - t0;
  if (err) {
    r.text = String("ERROR JSON ") + err.c_str();
    return r;
  }
  if (provider == ANTHROPIC) {
    if (doc["stop_reason"] == "refusal") {
      r.text = REFUSAL_TEXT;
      r.ok = true;
      return r;
    }
    for (JsonObject block : doc["content"].as<JsonArray>()) {
      if (block["type"] == "text") r.text += block["text"].as<const char*>();
    }
  } else if (provider == OPENAI) {
    r.text = doc["choices"][0]["message"]["content"].as<const char*>();
  } else {
    JsonObject cand = doc["candidates"][0];
    if (!doc["promptFeedback"]["blockReason"].isNull() || cand.isNull()) {
      r.text = REFUSAL_TEXT;
      r.ok = true;
      return r;
    }
    for (JsonObject part : cand["content"]["parts"].as<JsonArray>()) {
      if (part["thought"] | false) continue;
      r.text += part["text"] | "";
    }
    if (r.text.length() == 0 && isRefusalFinish(cand["finishReason"].as<const char*>())) {
      r.text = REFUSAL_TEXT;
      r.ok = true;
      return r;
    }
  }
  r.ok = r.text.length() > 0;
  if (!r.ok) r.text = "ERROR EMPTY ANSWER";
  return r;
}
