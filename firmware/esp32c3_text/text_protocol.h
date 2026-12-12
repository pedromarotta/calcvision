// SPDX-License-Identifier: GPL-3.0-only
// CalcVision Plan B, modified 2026-12-08. TI-32/ChromaLock CBL2 contract.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string>
#include <vector>
namespace planb {
constexpr size_t MAX_QUESTION = 240, MAX_ANSWER = 1536, PAGE_SIZE = 96;
// Strict single-byte TI-83+/84+ string subset. Unlike upstream ArTICL,
// length is consumed as BYTES, not tokens; unknown tokens fail, never become '?'.
inline bool decode(const uint8_t* data, size_t len, std::string& out) {
  out.clear();
  if (len < 2 || (size_t(data[0]) + 256*data[1]) != len-2) return false;
  for (size_t i=2;i<len;i++) {
    uint8_t t=data[i]; char c=0;
    if ((t>='A'&&t<='Z')||(t>='0'&&t<='9')) c=t;
    else switch(t) {
      case 0x29:c=' ';break; case 0x10:c='(';break; case 0x11:c=')';break;
      case 0x70:c='+';break; case 0x71:case 0xb0:c='-';break;
      case 0x82:c='*';break; case 0x83:c='/';break; case 0xf0:c='^';break;
      case 0x6a:c='=';break; case 0x6b:c='<';break; case 0x6c:c='>';break;
      case 0x3a:c='.';break; case 0x2b:c=',';break; case 0x3e:c=':';break;
      default:return false;
    }
    out+=c; if(out.size()>MAX_QUESTION) return false;
  }
  return out.find_first_not_of(' ')!=std::string::npos;
}
inline std::string urlEncode(const std::string& s) {
  const char* hex="0123456789ABCDEF";std::string out;
  for(unsigned char c:s) {
    if((c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='-'||c=='_'||c=='.')out+=c;
    else {out+='%';out+=hex[c>>4];out+=hex[c&15];}
  }return out;
}
inline bool validAnswer(const std::string& s) {
  if(s.empty()||s.size()>MAX_ANSWER)return false;
  for(unsigned char c:s) if(!(c==' '||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||std::string("()+-*/^=<>.,:").find(c)!=std::string::npos))return false;
  return true;
}
inline std::vector<std::string> pages(const std::string& s) {
  std::vector<std::string> p;
  for(size_t i=0;i<s.size();i+=PAGE_SIZE)p.push_back(s.substr(i,PAGE_SIZE));
  return p;
}
// Bounded return encoding, all allowed glyphs are single-byte TI tokens.
inline std::vector<uint8_t> encode(const std::string& s) {
  std::vector<uint8_t> out={uint8_t(s.size()),uint8_t(s.size()>>8)};
  for(char c:s){uint8_t t=c;switch(c){
    case ' ':t=0x29;break;case '(':t=0x10;break;case ')':t=0x11;break;
    case '+':t=0x70;break;case '-':t=0x71;break;case '*':t=0x82;break;
    case '/':t=0x83;break;case '^':t=0xf0;break;case '=':t=0x6a;break;
    case '<':t=0x6b;break;case '>':t=0x6c;break;case '.':t=0x3a;break;
    case ',':t=0x2b;break;case ':':t=0x3e;break;}out.push_back(t);
  }return out;
}
}
