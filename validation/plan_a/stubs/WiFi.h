#pragma once
constexpr int WL_CONNECTED=1,WIFI_STA=1;
inline bool fakeWifi=true;
struct WiFiMock {int status(){return fakeWifi?WL_CONNECTED:0;} void reconnect(){} void mode(int){} void setSleep(bool){} void begin(const char*,const char*){} };
inline WiFiMock WiFi;
