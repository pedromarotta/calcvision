# C3 SuperMini text-only Plan B

See `../../docs/validation-plan-b-2026-12-08.md` for exact evidence and limitations. GPL-3.0-only modified TI-32 adaptation; see THIRD_PARTY.md and LICENSE.

Target: ESP32-C3, 4 MB flash, DIO, 160 MHz, USB CDC enabled. Numeric **GPIO4=TRS tip**, **GPIO5=TRS ring**, **GND=TRS sleeve** through an electrically validated bidirectional open-drain interface. Verify tip/ring continuity, never infer cable colors. GPIO4/5 can be external JTAG pins; this build does not enable external JTAG. Avoid straps GPIO2/8/9 (9=BOOT, 8 often LED), native USB GPIO18/19, flash GPIO12–17 and UART GPIO20/21. These are SoC pin constraints, not proof of every clone PCB revision: inspect actual SuperMini before wiring.

ESP GPIO is not 5 V tolerant. Measure actual TI link pullups, use compatible level translation/reference; no direct-connection authorization here. USB bench supply only initially. Do not attach battery branch and USB simultaneously; no flashing in this validation.

Copy config.local.h.example to config.local.h and enter own WiFi + Mac LAN URL; file ignored. No API key goes into firmware. Placeholder build works without configuration but cannot connect. Plain HTTP is only for trusted private bench LAN, no router forwarding or public exposure. The server defaults to loopback/mock; explicitly bind local LAN for the board.

CBL2: Send(C=2), Send(Str0) -> Get(S) until 1 -> Get(E), Get(N), Get(Str1). N is page count, E=1 error; errors are readable strings. Next: Send(C=15), Send(P), poll S, Get(Str1). Pages <=96 chars (6 rows x16). Input <=240 characters: uppercase A-Z, digits, space, arithmetic, comparisons, parentheses, decimal/comma/colon. Unsupported functions such as native sqrt/sin tokens fail explicitly: spell SQRT or SIN in uppercase letters and parentheses instead. Not a complete TI token parser. No camera.

Single-core network task uses queue handoff; CBL2 loop stays active while WiFi/HTTP waits. Timing still requires real hardware validation.
