#pragma once
#include "Arduino.h"
inline int mockHTTPCode=200,mockHTTPSize=3;inline std::string mockBody="X=1",mockContentType="text/plain";
struct MockString:std::string {using std::string::string;MockString(std::string s):std::string(s){}bool startsWith(const char*s){return find(s)==0;}};
struct HTTPClient {void setConnectTimeout(int){}void setTimeout(int){}void collectHeaders(const char**,int){}bool begin(WiFiClient&,const char*){return true;}int GET(){return mockHTTPCode;}int getSize(){return mockHTTPSize;}MockString header(const char*){return mockContentType;}String getString(){return mockBody;}void end(){}};
