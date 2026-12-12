// HTTPS call to the vision LLM (same request as host/calcvision/vision.py).
#pragma once

#include <Arduino.h>

struct LlmResult {
  bool ok = false;
  String text;      // model answer, or a short error for the calculator
  uint32_t ms = 0;  // upload + model time
};

// provider: 0 = Anthropic (claude-opus-5-5), 1 = OpenAI (chat completions),
// 2 = Google Gemini (generateContent, default gemini-3.5-flash).
LlmResult askVisionLlm(const uint8_t* jpeg, size_t len, int provider, const char* apiKey,
                       const char* model);
