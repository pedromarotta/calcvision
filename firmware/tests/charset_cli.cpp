// Host-side driver for charset.h (used by host/tests/test_cpp_parity.py).
// stdin: "page <width> <count>\n<line>\n<line>..."  or  "plot\n<expr>"   stdout: hex bytes
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

#include "../esp32s3_calcvision/charset.h"

int main() {
  std::string mode;
  std::cin >> mode;
  std::string out;
  if (mode == "page") {
    int width, n;
    std::cin >> width >> n;
    std::cin.get();
    std::vector<std::string> lines(n);
    for (auto& l : lines) std::getline(std::cin, l);
    cv::encodePage(lines, width, false, out);
  } else {
    std::string expr;
    std::cin >> expr;
    int tokens = 0;
    if (!cv::encodePlot(expr, out, tokens)) { std::cout << "FAIL\n"; return 0; }
  }
  for (unsigned char c : out) std::printf("%02x", c);
  std::printf("\n");
}
