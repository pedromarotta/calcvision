// TI-83+/84+ token bytes for CalcVision text. Mirrors host/calcvision/charset.py
// (whose table is verified against TI's tokenizer via tivars in the tests).
#pragma once

#include <cctype>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>

namespace cv {

inline uint8_t singleToken(char c) {
  c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
  if (c >= 'A' && c <= 'Z') return static_cast<uint8_t>(c);
  if (c >= '0' && c <= '9') return static_cast<uint8_t>(c);
  switch (c) {
    case ' ': return 0x29;
    case '+': return 0x70;
    case '-': return 0x71;
    case '*': return 0x82;
    case '/': return 0x83;
    case '^': return 0xF0;
    case '=': return 0x6A;
    case '(': return 0x10;
    case ')': return 0x11;
    case '.': return 0x3A;
    case ',': return 0x2B;
    case '!': return 0x2D;
    case '<': return 0x6B;
    case '>': return 0x6C;
    case ':': return 0x3E;
    case '[': return 0x06;
    case ']': return 0x07;
    case '{': return 0x08;
    case '}': return 0x09;
    default: return 0xAF;  // '?'
  }
}

// Appends one display character. Lowercase letters become 2-byte tokens
// (0xBB 0xB0.., skipping 0xBBBB) when `lowercase` is set, else uppercase.
inline void appendChar(std::string& out, char c, bool lowercase) {
  if (lowercase && c >= 'a' && c <= 'z') {
    int i = c - 'a';
    out += static_cast<char>(0xBB);
    out += static_cast<char>(i < 11 ? 0xB0 + i : 0xB1 + i);
    return;
  }
  out += static_cast<char>(singleToken(c));
}

// One page as fixed-width lines: the calculator shows line I with
// sub(Str1, W*(I-1)+1, W). Returns the token count (= width * lines).
inline int encodePage(const std::vector<std::string>& lines, int width, bool lowercase,
                      std::string& out) {
  out.clear();
  for (const std::string& line : lines) {
    for (int i = 0; i < width; ++i)
      appendChar(out, i < static_cast<int>(line.size()) ? line[i] : ' ', lowercase);
  }
  return width * static_cast<int>(lines.size());
}

// Graphable expression -> function tokens; unary minus -> negation token 0xB0.
inline bool encodePlot(const std::string& e, std::string& out, int& tokens) {
  struct F { const char* s; uint8_t t; };
  static const F funcs[] = {{"sqrt(", 0xBC}, {"sin(", 0xC2}, {"cos(", 0xC4}, {"tan(", 0xC6},
                            {"log(", 0xC0}, {"abs(", 0xB2}, {"ln(", 0xBE}, {"e^(", 0xBF},
                            {"pi", 0xAC}};
  out.clear();
  tokens = 0;
  char prev = 0;
  for (size_t i = 0; i < e.size();) {
    bool hit = false;
    for (const F& f : funcs) {
      size_t n = std::strlen(f.s);
      if (e.compare(i, n, f.s) == 0) {
        out += static_cast<char>(f.t);
        i += n;
        prev = f.s[n - 1] == '(' ? '(' : 'X';
        hit = true;
        break;
      }
    }
    if (hit) { ++tokens; continue; }
    char c = e[i++];
    if (c == ' ') continue;
    if (c == '-' && (prev == 0 || std::strchr("(+-*/^~", prev))) {
      out += static_cast<char>(0xB0);
      prev = '~';
    } else if ((c >= '0' && c <= '9') || c == 'X' || std::strchr("+-*/^().", c)) {
      out += static_cast<char>(singleToken(c));
      prev = c;
    } else {
      return false;
    }
    ++tokens;
  }
  return true;
}

}  // namespace cv
