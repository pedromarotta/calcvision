# Attribution and licensing

This isolated Plan B adaptation is GPL-3.0-only; LICENSE contains the complete license, without warranty. Modified 2026-12-08.

- ChromaLock, TI-32 v0.1 (2024), https://github.com/chromalock/TI-32, inspected commit `6fa0eeaa888b31a1b1c7a06295dd5fb71cde7e3f`. Adapted CBL2 callback/header structure, numeric command C=2, string question, Get(S)/Get(E)/Get(Str), and HTTP GET `/gpt/ask?question=` contract. Reduced launcher to visible AITEXT study tutor; command 15 is explicitly supported for paging, unlike upstream MAXCOMMAND=14. No upstream secrets files used.
- ArTICL, Christopher Mitchell/KermMartian, https://github.com/KermMartian/ArTICL, supplies CBL2/TIVar/TICL; installed library copyright 2011–2019, own license distributed by library. It is linked, not copied here. Decoder here avoids upstream unknown-token substitution and byte/token-count ambiguity.
- Arduino ESP32 core 4.0.0, Espressif; external toolchain dependency.
- tivars_lib_py, TI-Toolkit: existing project dependency used to tokenize calculator program and typed fixture.
