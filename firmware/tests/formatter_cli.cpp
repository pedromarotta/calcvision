// Host-side driver for the firmware formatter (used by host/tests/test_cpp_parity.py).
// stdin: width\nlines\n<raw text>   stdout: pages separated by "\f\n", then "\x1ePLOT:<expr>"
#include <iostream>
#include <iterator>
#include <string>

#include "../esp32s3_calcvision/formatter.h"

int main() {
  int width = 0, per = 0;
  std::cin >> width >> per;
  std::cin.get();
  std::string raw((std::istreambuf_iterator<char>(std::cin)), std::istreambuf_iterator<char>());
  cv::Pages pages;
  std::string plot;
  bool has = false;
  cv::formatAnswer(raw, width, per, pages, plot, has);
  for (size_t p = 0; p < pages.size(); ++p) {
    if (p) std::cout << "\f\n";
    for (const auto& l : pages[p]) std::cout << l << "\n";
  }
  std::cout << "\x1ePLOT:" << (has ? plot : std::string("-")) << "\n";
}
