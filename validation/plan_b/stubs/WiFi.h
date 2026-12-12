#pragma once
constexpr int WL_CONNECTED=1,WIFI_STA=1;
struct WiFiType {int status(){return 1;}void begin(const char*,const char*){}void mode(int){}};inline WiFiType WiFi;struct WiFiClient{};
