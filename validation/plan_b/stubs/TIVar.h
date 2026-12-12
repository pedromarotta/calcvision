#pragma once
#include "CBL2.h"
// Real transport is mocked in callback test, not evidence of physical BCD.
struct TIVar {static int sizeOfReal(Endpoint){return 9;}static int realToLong8x(uint8_t*p,Endpoint){return p[0];}static int longToReal8x(int n,uint8_t*p,Endpoint){p[0]=n;return 9;}static void intToSizeWord(int n,uint8_t*p){p[0]=n;p[1]=n>>8;}};
