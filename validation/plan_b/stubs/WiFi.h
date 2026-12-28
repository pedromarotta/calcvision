#pragma once
#include <string>
constexpr int WL_CONNECTED=1,WIFI_STA=1,WIFI_POWER_8_5dBm=34;
// Mock radio: records call order so tests can prove TX power is applied before begin().
struct WiFiType {
  int mockStatus=1,txPower=80; bool mockTxOk=true; std::string calls;
  int status(){return mockStatus;}
  void begin(const char*,const char*){calls+="B";}
  void mode(int){}
  bool setTxPower(int p){calls+="P";if(mockTxOk)txPower=p;return mockTxOk;}
  int getTxPower(){return txPower;}
};
inline WiFiType WiFi;struct WiFiClient{};
