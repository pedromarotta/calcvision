// C++ port of host/calcvision/formatter.py. Keep the two in step.
#include "formatter.h"

#include <cctype>
#include <cstdint>
#include <cstring>

namespace cv {
namespace {

const char* SAFE_PUNCT = "+-*/^=().,!?<>[]{}: ";

bool isAlnum(char c) { return std::isalnum(static_cast<unsigned char>(c)) != 0; }
bool isAlpha(char c) { return std::isalpha(static_cast<unsigned char>(c)) != 0; }
bool isSafe(char c) { return isAlnum(c) || (c && std::strchr(SAFE_PUNCT, c) != nullptr); }

void replaceAll(std::string& s, const std::string& from, const std::string& to) {
  if (from.empty()) return;
  size_t pos = 0;
  while ((pos = s.find(from, pos)) != std::string::npos) {
    s.replace(pos, from.size(), to);
    pos += to.size();
  }
}

std::string trim(const std::string& s) {
  size_t a = s.find_first_not_of(" \t");
  if (a == std::string::npos) return "";
  size_t b = s.find_last_not_of(" \t");
  return s.substr(a, b - a + 1);
}

Lines split(const std::string& s, char sep) {
  Lines out;
  size_t start = 0;
  while (true) {
    size_t nl = s.find(sep, start);
    if (nl == std::string::npos) { out.push_back(s.substr(start)); break; }
    out.push_back(s.substr(start, nl - start));
    start = nl + 1;
  }
  return out;
}

Lines splitLines(const std::string& s) { return split(s, '\n'); }

std::string join(const Lines& lines, char sep) {
  std::string out;
  for (size_t i = 0; i < lines.size(); ++i) {
    if (i) out += sep;
    out += lines[i];
  }
  return out;
}

std::string joinLines(const Lines& lines) { return join(lines, '\n'); }

// Read a {...} group starting at s[i]=='{' (no nesting inside). Returns end index past '}'.
bool readGroup(const std::string& s, size_t i, std::string& inner, size_t& end) {
  while (i < s.size() && s[i] == ' ') ++i;
  if (i >= s.size() || s[i] != '{') return false;
  size_t j = i + 1;
  while (j < s.size() && s[j] != '}') {
    if (s[j] == '{') return false;  // nested: resolved on a later pass
    ++j;
  }
  if (j >= s.size()) return false;
  inner = s.substr(i + 1, j - i - 1);
  end = j + 1;
  return true;
}

std::string group(const std::string& x) {
  std::string t = trim(x);
  bool simple = !t.empty();
  for (char c : t) if (!(isAlnum(c) || c == '.')) simple = false;
  return simple ? t : "(" + t + ")";
}

// One pass over structural LaTeX: \frac, \sqrt, ^{}, _{}, \text{}.
std::string structural(const std::string& s) {
  std::string out;
  size_t i = 0;
  while (i < s.size()) {
    if (s[i] == '\\') {
      size_t j = i + 1;
      while (j < s.size() && isAlpha(s[j])) ++j;
      std::string cmd = s.substr(i + 1, j - i - 1);
      std::string a, b;
      size_t e1, e2;
      if ((cmd == "frac" || cmd == "dfrac" || cmd == "tfrac") && readGroup(s, j, a, e1) &&
          readGroup(s, e1, b, e2)) {
        out += group(a) + "/" + group(b);
        i = e2;
        continue;
      }
      if (cmd == "sqrt") {
        size_t k = j;
        const char* fn = "sqrt(";
        while (k < s.size() && s[k] == ' ') ++k;
        if (k < s.size() && s[k] == '[') {  // \sqrt[3]{x} is cbrt; any other index is dropped like the Python
          size_t close = s.find(']', k);
          if (close != std::string::npos) {
            if (trim(s.substr(k + 1, close - k - 1)) == "3") fn = "cbrt(";
            k = close + 1;
          }
        }
        if (readGroup(s, k, a, e1)) {
          out += fn + a + ")";
          i = e1;
          continue;
        }
      }
      if ((cmd == "text" || cmd == "mathrm" || cmd == "mathbf" || cmd == "operatorname") &&
          readGroup(s, j, a, e1)) {
        out += a;
        i = e1;
        continue;
      }
    }
    if (s[i] == '^' || s[i] == '_') {
      std::string a;
      size_t e1;
      if (readGroup(s, i + 1, a, e1)) {
        if (s[i] == '^') out += a.size() > 1 ? "^(" + a + ")" : "^" + a;
        else out += a;
        i = e1;
        continue;
      }
    }
    out += s[i++];
  }
  return out;
}

struct Pair { const char* from; const char* to; };

// Same table as LATEX_WORDS in formatter.py, longest keys first.
const Pair LATEX_WORDS[] = {
  {"\\displaystyle", ""}, {"\\rightarrow", "->"}, {"\\Rightarrow", "=>"}, {"\\implies", "=>"},
  {"\\approx", "~="}, {"\\lambda", "lambda"}, {"\\mathrm", ""}, {"\\mathbf", ""},
  {"\\qquad", " "}, {"\\infty", "inf"}, {"\\theta", "theta"}, {"\\alpha", "alpha"},
  {"\\Delta", "delta"}, {"\\delta", "delta"}, {"\\omega", "omega"}, {"\\times", "*"},
  {"\\right", ""}, {"\\cdot", "*"}, {"\\beta", "beta"}, {"\\quad", " "}, {"\\left", ""},
  {"\\text", ""}, {"\\leq", "<="}, {"\\geq", ">="}, {"\\neq", "!="}, {"\\div", "/"},
  {"\\sin", "sin"}, {"\\cos", "cos"}, {"\\tan", "tan"}, {"\\log", "log"}, {"\\exp", "exp"},
  {"\\int", "int"}, {"\\sum", "sum"}, {"\\lim", "lim"}, {"\\pm", "+-"}, {"\\mp", "-+"},
  {"\\pi", "pi"}, {"\\mu", "mu"}, {"\\le", "<="}, {"\\ge", ">="}, {"\\ne", "!="},
  {"\\to", "->"}, {"\\ln", "ln"}, {"\\,", " "}, {"\\;", " "}, {"\\!", ""},
};

std::string latexWords(const std::string& s) {
  std::string out;
  size_t i = 0;
  while (i < s.size()) {
    bool hit = false;
    if (s[i] == '\\') {
      for (const Pair& p : LATEX_WORDS) {
        size_t n = std::strlen(p.from);
        if (s.compare(i, n, p.from) != 0) continue;
        bool alphaEnd = isAlpha(p.from[n - 1]);
        if (alphaEnd && i + n < s.size() && isAlpha(s[i + n])) continue;
        out += p.to;
        i += n;
        hit = true;
        break;
      }
    }
    if (!hit) out += s[i++];
  }
  // Unknown commands vanish, then any leftover backslash.
  std::string out2;
  for (size_t k = 0; k < out.size();) {
    if (out[k] == '\\') {
      size_t j = k + 1;
      while (j < out.size() && isAlpha(out[j])) ++j;
      k = j;
      continue;
    }
    out2 += out[k++];
  }
  return out2;
}

// UTF-8 code point -> ASCII replacement (same as UNICODE_MAP; NFKD for accents).
const char* unicodeMap(uint32_t cp) {
  switch (cp) {
    case 0x00D7: case 0x00B7: case 0x22C5: case 0x2219: return "*";
    case 0x00F7: return "/";
    case 0x2212: case 0x2013: case 0x2014: case 0x2022: return "-";
    case 0x00B1: return "+-";
    case 0x221A: return "sqrt";
    case 0x221B: return "cbrt";
    case 0x03C0: return "pi";
    case 0x03B8: return "theta";
    case 0x03B1: return "alpha";
    case 0x03B2: return "beta";
    case 0x0394: case 0x03B4: return "delta";
    case 0x03BB: return "lambda";
    case 0x03BC: return "mu";
    case 0x03C9: return "omega";
    case 0x221E: return "inf";
    case 0x2264: return "<=";
    case 0x2265: return ">=";
    case 0x2260: return "!=";
    case 0x2248: return "~=";
    case 0x2192: return "->";
    case 0x21D2: return "=>";
    case 0x222B: return "int";
    case 0x2211: return "sum";
    case 0x00B0: return " deg";
    case 0x2032: return "'";
    case 0x00B2: return "^2";
    case 0x00B3: return "^3";
    case 0x00B9: return "^1";
    case 0x2070: return "^0";
    case 0x2074: return "^4";
    case 0x2075: return "^5";
    case 0x2076: return "^6";
    case 0x2077: return "^7";
    case 0x2078: return "^8";
    case 0x2079: return "^9";
    case 0x207B: return "-";
    case 0x00BD: return "1/2";
    case 0x00BC: return "1/4";
    case 0x00BE: return "3/4";
    case 0x2018: case 0x2019: case 0x201C: case 0x201D: return "";
    case 0x2026: return "...";
    case 0x00E1: case 0x00E0: case 0x00E4: case 0x00E2: return "a";
    case 0x00E9: case 0x00E8: case 0x00EB: case 0x00EA: return "e";
    case 0x00ED: case 0x00EC: case 0x00EF: case 0x00EE: return "i";
    case 0x00F3: case 0x00F2: case 0x00F6: case 0x00F4: return "o";
    case 0x00FA: case 0x00F9: case 0x00FC: case 0x00FB: return "u";
    case 0x00F1: return "n";
    case 0x00C1: return "A";
    case 0x00C9: return "E";
    case 0x00CD: return "I";
    case 0x00D3: return "O";
    case 0x00DA: return "U";
    case 0x00D1: return "N";
    default: return nullptr;
  }
}

std::string mapUnicode(const std::string& s) {
  std::string out;
  std::string sup;  // pending run of superscripts: one exponent, 10^(-3)
  auto flushSup = [&] {
    if (sup.size() > 1) out += "^(" + sup + ")";
    else if (!sup.empty()) out += sup == "-" ? sup : "^" + sup;
    sup.clear();
  };
  size_t i = 0;
  while (i < s.size()) {
    unsigned char c = static_cast<unsigned char>(s[i]);
    if (c < 0x80) { flushSup(); out += s[i++]; continue; }
    uint32_t cp = 0;
    int n = 0;
    if ((c & 0xE0) == 0xC0) { cp = c & 0x1F; n = 1; }
    else if ((c & 0xF0) == 0xE0) { cp = c & 0x0F; n = 2; }
    else if ((c & 0xF8) == 0xF0) { cp = c & 0x07; n = 3; }
    else { ++i; continue; }
    if (i + n >= s.size()) break;  // truncated sequence
    const bool afterDigit = i > 0 && s[i - 1] >= '0' && s[i - 1] <= '9';
    for (int k = 1; k <= n; ++k)
      cp = (cp << 6) | (static_cast<unsigned char>(s[i + k]) & 0x3F);
    i += n + 1;
    const char* r = unicodeMap(cp);
    if (r && r[0] == '^') { sup += r[1]; continue; }
    if (cp == 0x207B) { sup += '-'; continue; }
    flushSup();
    if (afterDigit && cp >= 0x00BC && cp <= 0x00BE) out += ' ';  // 1½ is 1 1/2, not 11/2
    if (r) out += r;  // unknown non-ASCII is dropped
  }
  flushSup();
  return out;
}

// "**" is a power in x**2 and x ** 2; otherwise it is a Markdown bold marker and is dropped.
// After a letter, digit or ")", an exponent is a digit, "(", "-" or one letter: "1)**Factor**" is bold.
std::string stars(const std::string& s) {
  std::string out;
  bool bold = false;
  for (size_t i = 0; i < s.size(); ++i) {
    if (s[i] == '\n') bold = false;
    if (s.compare(i, 2, "**") != 0) { out += s[i]; continue; }
    const char prev = i > 0 ? s[i - 1] : '\0';
    const char next = i + 2 < s.size() ? s[i + 2] : '\0';
    const bool oneLetter = isAlpha(next) && !(i + 3 < s.size() && isAlpha(s[i + 3])) &&
                           s.compare(i + 3, 2, "**") != 0;
    const bool exponent = oneLetter || (isAlnum(next) && !isAlpha(next)) || next == '(' || next == '-';
    if (!bold && (((isAlnum(prev) || prev == ')') && exponent) || (prev == ' ' && next == ' ')))
      out += '^';
    else
      bold = !bold;
    ++i;
  }
  return out;
}

// False for text that cannot be all of what is between two bars: empty, "2-", "B)=P(B".
bool isWhole(const std::string& expr) {
  int depth = 0;
  for (char c : expr) {
    depth += (c == '(') - (c == ')');
    if (depth < 0) return false;
  }
  return depth == 0 && !expr.empty() && !std::strchr("+-*/^=", expr.back());
}

// |x-3| -> abs(x-3). A bar with no partner, as in an odd count or P(A|B), becomes a space.
std::string bars(const std::string& line) {
  Lines parts = split(line, '|');
  const bool odd = parts.size() % 2 == 0;
  Lines open = {parts[0]};  // after the first: the text after each bar still waiting for its partner
  for (size_t i = 1; i < parts.size(); ++i) {
    const std::string inner = trim(open.back());
    if (!odd && open.size() > 1 && isWhole(inner)) {
      open.pop_back();
      std::string& before = open.back();
      if (!before.empty() && isAlpha(before.back())) before += ' ';  // ln|x| -> ln abs(x)
      before += "abs(" + inner + ")" + parts[i];
    } else {
      open.push_back(parts[i]);
    }
  }
  return join(open, ' ');
}

const char* asciiFix(char c) {
  switch (c) {
    case '"': case '\'': case '`': case '\\': case '$': return "";
    case '_': case '\t': return " ";
    case '&': return "and";
    case '@': return "at";
    case '#': return "no.";
    case '%': return "pct";
    case ';': return ",";
    case '~': return "=";
    default: return nullptr;
  }
}

}  // namespace

std::string normalize(const std::string& text) {
  std::string t = text;
  replaceAll(t, "\r\n", "\n");
  replaceAll(t, "\r", "\n");

  // Markdown: code fences, headings, bullets (bold is handled by stars() below).
  for (size_t p; (p = t.find("```")) != std::string::npos;) {
    size_t e = p + 3;
    while (e < t.size() && isAlpha(t[e])) ++e;
    t.erase(p, e - p);
  }
  replaceAll(t, "__", "");
  Lines ls = splitLines(t);
  for (std::string& l : ls) {
    size_t i = 0;
    while (i < l.size() && i < 3 && l[i] == ' ') ++i;
    size_t h = i;
    while (h < l.size() && l[h] == '#' && h - i < 6) ++h;
    if (h > i) {
      while (h < l.size() && (l[h] == ' ' || l[h] == '\t')) ++h;
      l = l.substr(h);
    }
    size_t b = l.find_first_not_of(" \t");
    if (b != std::string::npos && (l[b] == '-' || l[b] == '*') && b + 1 < l.size() &&
        (l[b + 1] == ' ' || l[b + 1] == '\t')) {
      size_t r = l.find_first_not_of(" \t", b + 1);
      l = std::string(1, l[b]) + " " + (r == std::string::npos ? std::string() : l.substr(r));
    }
  }
  t = joinLines(ls);

  // LaTeX delimiters.
  replaceAll(t, "$$", "");
  replaceAll(t, "\\[", "");
  replaceAll(t, "\\]", "");
  replaceAll(t, "\\(", "");
  replaceAll(t, "\\)", "");
  for (int pass = 0; pass < 4; ++pass) t = structural(t);
  t = latexWords(t);

  t = mapUnicode(t);

  // Derivative prime: u' -> du, y'' -> d2y (no apostrophe token on the TI).
  {
    std::string o;
    for (size_t i = 0; i < t.size(); ++i) {
      if (isAlpha(t[i]) && i + 1 < t.size() && t[i + 1] == '\'') {
        const char letter = t[i];
        int order = 0;
        while (i + 1 < t.size() && t[i + 1] == '\'') { ++i; ++order; }
        o += 'd';
        if (order > 1) o += std::to_string(order);
        o += letter;
      } else {
        o += t[i];
      }
    }
    t = o;
  }

  t = stars(t);
  ls = splitLines(t);
  for (std::string& l : ls) l = bars(l);
  t = joinLines(ls);

  // Charset filter.
  {
    std::string o;
    for (char c : t) {
      if (c == '\n' || isSafe(c)) o += c;
      else if (const char* r = asciiFix(c)) o += r;
      else o += ' ';
    }
    t = o;
  }
  replaceAll(t, "==", "=");

  // Tidy spaces and blank lines.
  {
    std::string o;
    for (char c : t) {
      if (c == ' ' && !o.empty() && o.back() == ' ') continue;
      o += c;
    }
    t = o;
  }
  ls = splitLines(t);
  for (std::string& l : ls) l = trim(l);
  t = joinLines(ls);
  while (t.find("\n\n\n") != std::string::npos) replaceAll(t, "\n\n\n", "\n\n");
  size_t a = t.find_first_not_of(" \n");
  if (a == std::string::npos) return "";
  size_t b = t.find_last_not_of(" \n");
  return t.substr(a, b - a + 1);
}

Lines wrapLine(const std::string& line, int width) {
  Lines lines;
  if (line.empty()) return {""};
  std::string cur;
  size_t i = 0;
  const size_t W = static_cast<size_t>(width);
  while (i <= line.size()) {
    size_t sp = line.find(' ', i);
    if (sp == std::string::npos) sp = line.size();
    std::string word = line.substr(i, sp - i);
    i = sp + 1;
    while (!word.empty()) {
      if (cur.empty()) {
        cur = word.substr(0, W);
        word = word.size() > W ? word.substr(W) : "";
        if (!word.empty()) { lines.push_back(cur); cur.clear(); }
      } else if (cur.size() + 1 + word.size() <= W) {
        cur += " " + word;
        word.clear();
      } else if (word.size() > W && static_cast<int>(W) - static_cast<int>(cur.size()) - 1 >= 4) {
        size_t room = W - cur.size() - 1;
        lines.push_back(cur + " " + word.substr(0, room));
        cur.clear();
        word = word.substr(room);
      } else {
        lines.push_back(cur);
        cur.clear();
      }
    }
  }
  if (!cur.empty()) lines.push_back(cur);
  if (lines.empty()) lines.push_back("");
  return lines;
}

Lines wrap(const std::string& text, int width) {
  Lines out;
  for (const std::string& raw : splitLines(text)) {
    Lines w = wrapLine(raw, width);
    out.insert(out.end(), w.begin(), w.end());
  }
  while (!out.empty() && out.back().empty()) out.pop_back();
  return out;
}

Pages paginate(const Lines& lines, int perPage) {
  Pages pages;
  for (size_t i = 0; i < lines.size(); i += perPage) {
    size_t e = i + perPage < lines.size() ? i + perPage : lines.size();
    pages.emplace_back(lines.begin() + i, lines.begin() + e);
  }
  if (pages.empty()) pages.push_back({""});
  return pages;
}

bool normalizePlot(const std::string& expr, std::string& out) {
  std::string e;
  const auto isNumber = [](char c) { return c == '.' || (c >= '0' && c <= '9'); };
  bool gap = false;
  for (char c : expr) {
    if (c == ' ' || c == '\t') { gap = true; continue; }
    if (gap && !e.empty() && isNumber(e.back()) && isNumber(c)) return false;  // 1 1/2 would become 11/2
    gap = false;
    e += c;
  }
  replaceAll(e, "**", "^");
  std::string r;
  for (size_t i = 0; i < e.size(); ++i) {
    bool lowerBefore = i > 0 && std::islower(static_cast<unsigned char>(e[i - 1]));
    bool lowerAfter = i + 1 < e.size() && std::islower(static_cast<unsigned char>(e[i + 1]));
    r += (e[i] == 'x' && !lowerBefore && !lowerAfter) ? 'X' : e[i];
  }
  if (r.empty()) return false;
  int depth = 0;
  for (char c : r) {
    if (!(std::isdigit(static_cast<unsigned char>(c)) || std::islower(static_cast<unsigned char>(c)) ||
          std::strchr("X+-*/^().", c)))
      return false;
    if (c == '(') ++depth;
    if (c == ')') --depth;
  }
  if (depth != 0) return false;
  static const char* allowed[] = {"sin", "cos", "tan", "ln", "log", "sqrt", "abs", "pi", "e"};
  for (size_t i = 0; i < r.size();) {
    if (!std::islower(static_cast<unsigned char>(r[i]))) { ++i; continue; }
    size_t j = i;
    while (j < r.size() && std::islower(static_cast<unsigned char>(r[j]))) ++j;
    std::string w = r.substr(i, j - i);
    bool ok = false;
    for (const char* a : allowed) if (w == a) ok = true;
    if (!ok) return false;
    if (w == "e" && r.compare(j, 2, "^(") != 0) return false;  // only e^(
    i = j;
  }
  out = r;
  return true;
}

void formatAnswer(const std::string& raw, int width, int perPage, Pages& pages,
                  std::string& plot, bool& hasPlot) {
  std::string clean = normalize(raw);
  hasPlot = false;
  Lines ls = splitLines(clean);
  for (size_t i = 0; i < ls.size(); ++i) {
    std::string l = trim(ls[i]);
    if (l.compare(0, 2, "Y1") != 0) continue;
    size_t k = 2;
    while (k < l.size() && l[k] == ' ') ++k;
    if (k >= l.size() || l[k] != '=') continue;
    std::string expr = trim(l.substr(k + 1));
    if (expr.empty()) continue;
    ls.erase(ls.begin() + i);
    hasPlot = normalizePlot(expr, plot);
    break;
  }
  std::string body = joinLines(ls);
  size_t a = body.find_first_not_of(" \n");
  size_t b = body.find_last_not_of(" \n");
  body = a == std::string::npos ? "" : body.substr(a, b - a + 1);
  pages = paginate(wrap(body, width), perPage);
}

}  // namespace cv
