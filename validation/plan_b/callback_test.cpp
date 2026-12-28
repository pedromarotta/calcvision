// SPDX-License-Identifier: GPL-3.0-only
// Execute actual sketch callbacks with mocked Arduino/network/real-number transport.
#include "../../firmware/esp32c3_text/esp32c3_text.ino"
#include <cassert>
#include <iostream>
void sendReal(char name,int n){header[3]=name;data[0]=n;assert(received(VarTypes82::VarReal,CALC82,9)==0);}
int getReal(char name){header[3]=name;int hl,dl;data_callback cb=nullptr;assert(requested(VarTypes82::VarReal,CALC82,&hl,&dl,&cb)==0);assert(hl==13&&dl==9);return data[0];}
int main(){
 setup();sendReal('C',2);assert(getReal('S')==0);
 auto raw=planb::encode("SOLVE X^2+2*X-3=0");memcpy(data,raw.data(),raw.size());header[3]=0xaa;
 assert(received(VarTypes82::VarString,CALC82,raw.size())==0);assert(question=="SOLVE X^2+2*X-3=0");
 answer=planb::pages(std::string(200,'A'));page=0;status=1;command=-1;argument=false;
 assert(getReal('N')==3);sendReal('C',15);sendReal('P',2);assert(getReal('S')==1);
 header[3]=0xaa;header[4]=1;int hl,dl;data_callback cb;
 assert(requested(VarTypes82::VarString,CALC82,&hl,&dl,&cb)==0);assert(dl==10&&header[4]==1);
 std::string decoded;assert(planb::decode(data,dl,decoded)&&decoded==std::string(8,'A'));
 sendReal('C',15);sendReal('P',99);assert(getReal('E')==1);
 sendReal('C',2);data[0]=1;data[1]=0;data[2]=0xbb;assert(received(VarTypes82::VarString,CALC82,3)==0);assert(getReal('E')==1);
 command=-1;status=1;argument=false;sendReal('C',2);mockMillis=10001;loop();assert(getReal('E')==1);
 question="X";worker(nullptr);assert(reinterpret_cast<Result*>(mockResult)->ok);
 mockHTTPCode=-1;worker(nullptr);assert(!reinterpret_cast<Result*>(mockResult)->ok);
 mockHTTPCode=200;mockContentType="application/json";worker(nullptr);assert(!reinterpret_cast<Result*>(mockResult)->ok);
 mockContentType="text/plain";mockBody="<html>";worker(nullptr);assert(!reinterpret_cast<Result*>(mockResult)->ok);
 auto text=[]{return std::string(reinterpret_cast<Result*>(mockResult)->text);};
 WiFi.mockStatus=0;WiFi.calls="";worker(nullptr);assert(WiFi.calls=="PB");assert(WiFi.txPower==WIFI_POWER_8_5dBm);assert(text()=="WIFI OFFLINE");
 WiFi.mockTxOk=false;WiFi.txPower=80;WiFi.calls="";worker(nullptr);assert(WiFi.calls=="P");assert(text()=="WIFI TX POWER ERROR");
 WiFi.mockTxOk=true;WiFi.mockStatus=1;WiFi.calls="";worker(nullptr);assert(WiFi.calls=="");
 std::cout<<"Actual sketch callback mock PASS: typed question, S/E/N, page 15, string reply, invalid token/page, TX power before begin\n";
}
