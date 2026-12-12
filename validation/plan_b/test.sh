#!/bin/sh
set -eu
.venv/bin/python validation/plan_b/build_program.py
mkdir -p validation/plan_b/build
clang++ -std=c++17 -Wall -Wextra -pedantic validation/plan_b/protocol_cli.cpp -o validation/plan_b/build/protocol_cli
node --test validation/plan_b/test.mjs
.venv/bin/python validation/plan_b/check_tokens.py
clang++ -std=c++17 -Wall -Wextra -Ivalidation/plan_b/stubs validation/plan_b/callback_test.cpp -o validation/plan_b/build/callback_test
validation/plan_b/build/callback_test
