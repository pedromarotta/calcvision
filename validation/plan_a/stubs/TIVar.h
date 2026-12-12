#pragma once
#include "CBL2.h"
struct TIVar {
static int sizeOfReal(Endpoint){return 9;}
static int sizeWordToInt(const uint8_t*p){return p[0]|p[1]<<8;}
static void intToSizeWord(int n,uint8_t*p){p[0]=n&255;p[1]=(n>>8)&255;}
static int longToReal8x(long long n,uint8_t*p,Endpoint){
 memset(p,0,9); if(n<0){p[0]=0x80;n=-n;} auto s=std::to_string(n);p[1]=0x80+s.size()-1;
 for(size_t i=0;i<s.size();i++)p[2+i/2]|=(s[i]-'0')<<((i%2)?0:4);return 9;
}
};
