#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <string>
using String = std::string;
using SemaphoreHandle_t = void*;
using TaskHandle_t = void*;
constexpr int portMAX_DELAY=0, pdTRUE=1, pdPASS=1, OUTPUT=1, HIGH=1, LOW=0;
inline uint32_t fakeMs=0;
inline uint32_t millis(){return fakeMs;}
inline void delay(int n){fakeMs+=n;}
inline bool fakePsram=true;
inline bool psramFound(){return fakePsram;}
inline void pinMode(int,int){} inline void digitalWrite(int,int){}
inline int constrain(int n,int a,int b){return std::max(a,std::min(b,n));}
inline void* xSemaphoreCreateMutex(){return (void*)1;}
inline void xSemaphoreTake(void*,int){} inline void xSemaphoreGive(void*){}
inline int xTaskCreatePinnedToCore(void(*)(void*),const char*,int,void*,int,void** out,int){*out=(void*)1;return pdPASS;}
inline void xTaskNotifyGive(void*){} inline void ulTaskNotifyTake(int,int){}
struct SerialMock {void begin(int){} void println(const char*){} template<class...T>void printf(const char*,T...){} };
inline SerialMock Serial;
inline bool fakeClock=true;
inline void configTime(long,int,const char*,const char*){}
inline bool getLocalTime(struct tm*,uint32_t){return fakeClock;}
