#pragma once
#include "Arduino.h"
enum Endpoint { TI84 };
using data_callback = uint8_t(*)(int);
namespace VarTypes82 {constexpr int VarRList=1,VarURList=2,VarString=4;}
namespace VarTypes84PCSE {constexpr int VarRList=5;}
namespace VarTypes85 {constexpr int VarRList=6;}
constexpr int ERR_READ_TIMEOUT=99;
struct CBL2 {void setLines(int,int){} void resetLines(){} template<class...T>void setupCallbacks(T...){} int eventLoopTick(){return 0;} };
