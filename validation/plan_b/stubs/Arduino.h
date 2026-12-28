#pragma once
#include <cstdint>
#include <cstring>
#include <string>
using String=std::string;
struct SerialType {void begin(int){} void println(const char*){} template<class...T>void printf(const char*,T...){}}; inline SerialType Serial;
using QueueHandle_t=void*;constexpr int portMAX_DELAY=1,pdTRUE=1,pdPASS=1;
inline unsigned mockMillis=0;inline unsigned millis(){return mockMillis;} inline void delay(int){} inline int pdMS_TO_TICKS(int n){return n;}
inline void vTaskDelay(int n){mockMillis+=n;} inline void vTaskDelete(void*){}
inline unsigned char mockResult[1600];inline int xQueueSend(void*,void*p,int){memcpy(mockResult,p,1538);return 1;}inline int xQueueReceive(void*,void*,int){return 0;}
inline void* xQueueCreate(int,int){return (void*)1;}
inline int xTaskCreate(void(*)(void*),const char*,int,void*,int,void*){return 1;}
