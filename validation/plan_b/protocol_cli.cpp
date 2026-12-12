// SPDX-License-Identifier: GPL-3.0-only
#include "../../firmware/esp32c3_text/text_protocol.h"
#include <iostream>
#include <iomanip>
int main(int argc,char**argv){
 if(argc!=3)return 2;
 std::string op=argv[1],s=argv[2];
 if(op=="decode"){
  if(s.size()%2)return 3;std::vector<uint8_t>b;
  for(size_t i=0;i<s.size();i+=2)b.push_back(std::stoi(s.substr(i,2),nullptr,16));
  std::string out;if(!planb::decode(b.data(),b.size(),out))return 3;
  std::cout<<out<<"\n"<<"/gpt/ask?question="<<planb::urlEncode(out)<<"\n";
 }else if(op=="answer"){
  if(!planb::validAnswer(s))return 4;
  for(auto&p:planb::pages(s)){
   auto raw=planb::encode(p);std::string check;
   if(!planb::decode(raw.data(),raw.size(),check)||check!=p)return 5;
   for(auto c:raw)std::cout<<std::hex<<std::setfill('0')<<std::setw(2)<<int(c);
   std::cout<<"\n";
  }
 }else return 2;
}
