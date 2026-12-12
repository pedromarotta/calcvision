// CalcVision answer formatter: C++ port of host/calcvision/formatter.py.
// Plain C++17, no Arduino headers, so tests compile it on the laptop and
// compare it with the Python version (host/tests/test_cpp_parity.py).
#pragma once

#include <string>
#include <vector>

namespace cv {

using Lines = std::vector<std::string>;
using Pages = std::vector<Lines>;

// Strip LaTeX/Markdown/Unicode; keep only characters the TI charset shows.
std::string normalize(const std::string& text);

// Word-aware hard wrap; tokens longer than width are split.
Lines wrapLine(const std::string& line, int width);
Lines wrap(const std::string& text, int width);
Pages paginate(const Lines& lines, int perPage);

// Make a Y1 expression graphable (x->X, only known functions) or return false.
bool normalizePlot(const std::string& expr, std::string& out);

// Full pipeline: raw LLM text -> pages + optional Y1 expression.
void formatAnswer(const std::string& raw, int width, int perPage,
                  Pages& pages, std::string& plot, bool& hasPlot);

}  // namespace cv
