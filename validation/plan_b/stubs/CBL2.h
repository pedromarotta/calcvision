#pragma once
#include "Arduino.h"
enum Endpoint{CALC82};namespace VarTypes82 {constexpr uint8_t VarReal=0,VarString=4;}
using data_callback=uint8_t(*)(int);
struct CBL2 {void setLines(int,int){} void resetLines(){} template<class...T>void setupCallbacks(T...){} void eventLoopTick(bool){}};
