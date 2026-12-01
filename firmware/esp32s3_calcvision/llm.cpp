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
  bool anthropic = provider == 0;
  String m = (model && *model) ? model : (anthropic ? ANTHROPIC_DEFAULT_MODEL : OPENAI_DEFAULT_MODEL);

  String prefix, suffix;
  if (anthropic) {
    // Effort "low" keeps the answer fast; "fallbacks" retries a refusal on another model.
    prefix = String("{\"model\":\"") + m +
             "\",\"max_tokens\":4000,\"output_config\":{\"effort\":\"low\"},"
             "\"fallbacks\":\"default\",\"system\":\"" + SYSTEM_PROMPT_JSON +
             "\",\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"image\",\"source\":"
             "{\"type\":\"base64\",\"media_type\":\"image/jpeg\",\"data\":\"";
    suffix = String("\"}},{\"type\":\"text\",\"text\":\"") + USER_PROMPT_JSON + "\"}]}]}";
  } else {
    prefix = String("{\"model\":\"") + m + "\",\"messages\":[{\"role\":\"system\",\"content\":\"" +
             SYSTEM_PROMPT_JSON + "\"},{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"" +
             USER_PROMPT_JSON + "\"},{\"type\":\"image_url\",\"image_url\":{\"url\":\"data:image/jpeg;base64,";
    suffix = "\"}}]}]}";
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
  http.useHTTP10(true);  // plain (non-chunked) body for the streaming JSON parser
  http.setTimeout(90000);
  http.setConnectTimeout(10000);
  if (!http.begin(tls, anthropic ? ANTHROPIC_URL : OPENAI_URL)) {
    free(body);
    r.text = "ERROR HTTPS SETUP";
    return r;
  }
  http.addHeader("content-type", "application/json");
  if (anthropic) {
    http.addHeader("x-api-key", apiKey);
    http.addHeader("anthropic-version", "2023-06-01");
    http.addHeader("anthropic-beta", "server-side-fallback-2026-07-01");
  } else {
    http.addHeader("authorization", String("Bearer ") + apiKey);
  }

  int code = http.POST(reinterpret_cast<uint8_t*>(body), bodyLen);
  free(body);
  if (code != 200) {
    r.text = code > 0 ? String("ERROR HTTP ") + code : String("ERROR NETWORK ") + code;
    if (code > 0) Serial.println(http.getString());  // API error JSON to the USB log only
    http.end();
    r.ms = millis() - t0;
    return r;
  }

  JsonDocument filter;
  if (anthropic) {
    filter["content"][0]["type"] = true;
    filter["content"][0]["text"] = true;
    filter["stop_reason"] = true;
  } else {
    filter["choices"][0]["message"]["content"] = true;
  }
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, http.getStream(), DeserializationOption::Filter(filter));
  http.end();
  r.ms = millis() - t0;
  if (err) {
    r.text = String("ERROR JSON ") + err.c_str();
    return r;
  }
  if (anthropic) {
    if (doc["stop_reason"] == "refusal") {
      r.text = "ANS: could not answer this one, try another photo";
      r.ok = true;
      return r;
    }
    for (JsonObject block : doc["content"].as<JsonArray>()) {
      if (block["type"] == "text") r.text += block["text"].as<const char*>();
    }
  } else {
    r.text = doc["choices"][0]["message"]["content"].as<const char*>();
  }
  r.ok = r.text.length() > 0;
  if (!r.ok) r.text = "ERROR EMPTY ANSWER";
  return r;
}
