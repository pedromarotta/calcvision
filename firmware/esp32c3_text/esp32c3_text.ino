// SPDX-License-Identifier: GPL-3.0-only
// Adapted from TI-32 v0.1, ChromaLock (2024), pinned in THIRD_PARTY.md.
// Modified 2026-12-08: C3 numeric pins, bounded tokens, async network, visible tutor.
#include <Arduino.h>
#include <CBL2.h>
#include <TIVar.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include "text_protocol.h"
#if __has_include("config.local.h")
#include "config.local.h"
#else
#define PLANB_WIFI_SSID ""
#define PLANB_WIFI_PASSWORD ""
#define PLANB_SERVER "http://192.168.1.2:8787"
#endif
// Workaround observed 2026-12-13 on one SuperMini + WPA2/WPA3 AP: default TX power never
// authenticated (reason 2), 8.5 dBm did. Cause not established. Override in config.local.h.
#ifndef PLANB_WIFI_TX_POWER
#define PLANB_WIFI_TX_POWER WIFI_POWER_8_5dBm
#endif
constexpr int TIP=4, RING=5;
static CBL2 cbl;
static uint8_t header[16], data[512];
static int command=-1, status=1, error=0, page=0;
static bool argument=false;
static uint32_t commandStarted=0;
static std::string question;
static std::vector<std::string> answer={"AI TUTOR READY"};
struct Result { bool ok; char text[1537]; };
static QueueHandle_t results;
static void finish(const char* msg, bool failed=false) {
  answer={msg};page=0;error=failed;status=1;command=-1;argument=false;
}
static void worker(void*) {
  Result result={false,{0}};
  bool powerOk=true;
  if(WiFi.status()!=WL_CONNECTED) {
    // Must run after WiFi.mode(WIFI_STA) started the STA (else it returns false) and before begin(),
    // which in core 4.0.0 does not restart Wi-Fi or touch TX power. Read back to prove it applied.
    bool set=WiFi.setTxPower(PLANB_WIFI_TX_POWER);
    int applied=WiFi.getTxPower();
    powerOk=set && applied==int(PLANB_WIFI_TX_POWER);
    Serial.printf("WIFI TX POWER set=%d applied=%d wanted=%d\n",set,applied,int(PLANB_WIFI_TX_POWER));
    if(powerOk) {
      WiFi.begin(PLANB_WIFI_SSID,PLANB_WIFI_PASSWORD);
      uint32_t start=millis();
      while(WiFi.status()!=WL_CONNECTED && millis()-start<10000) vTaskDelay(pdMS_TO_TICKS(20));
    }
  }
  if(!powerOk) strcpy(result.text,"WIFI TX POWER ERROR");
  else if(WiFi.status()!=WL_CONNECTED) strcpy(result.text,"WIFI OFFLINE");
  else {
    WiFiClient client; HTTPClient http;
    http.setConnectTimeout(3000);http.setTimeout(15000);
    const char* responseHeaders[]={"Content-Type"};http.collectHeaders(responseHeaders,1);
    std::string url=std::string(PLANB_SERVER)+"/gpt/ask?question="+planb::urlEncode(question);
    if(!http.begin(client,url.c_str())) strcpy(result.text,"HTTP SETUP ERROR");
    else {
      int code=http.GET();
      if(code!=200) strcpy(result.text,"HTTP ERROR OR TIMEOUT");
      else if(http.getSize()<1 || http.getSize()>1536 || !http.header("Content-Type").startsWith("text/plain"))
        strcpy(result.text,"BAD RESPONSE LENGTH");
      else {
        String body=http.getString();std::string s(body.c_str());
        if(body.length()==size_t(http.getSize()) && planb::validAnswer(s)) {result.ok=true;strcpy(result.text,s.c_str());}
        else strcpy(result.text,"BAD RESPONSE TEXT");
      }
      http.end();
    }
  }
  xQueueSend(results,&result,portMAX_DELAY);vTaskDelete(nullptr);
}
static int received(uint8_t type, Endpoint model, int len) {
  if(header[3]=='C' && type==VarTypes82::VarReal) {
    if(!status) return -1; // no overwrite of in-flight question on single-core C3
    if(len!=TIVar::sizeOfReal(model))return -1;
    int next=TIVar::realToLong8x(data,model);
    if(next!=2 && next!=15)return -1;
    command=next;status=0;error=0;argument=false;commandStarted=millis();return 0;
  }
  if(command==2 && !argument && type==VarTypes82::VarString) {
    if(!planb::decode(data,len,question)){finish("UNSUPPORTED INPUT TOKEN",true);return 0;}
    argument=true;return 0;
  }
  if(command==15 && !argument && type==VarTypes82::VarReal) {
    if(len!=TIVar::sizeOfReal(model))return -1;
    int p=TIVar::realToLong8x(data,model);
    if(p<0 || size_t(p)>=answer.size()){finish("PAGE OUT OF RANGE",true);return 0;}
    page=p;command=-1;status=1;return 0;
  }
  return -1;
}
static int requested(uint8_t type, Endpoint model, int* hlen,int* dlen,data_callback* cb) {
  uint8_t name=header[3], index=header[4];
  *cb=nullptr;memset(header,0,sizeof(header));
  if(name==0xaa && type==VarTypes82::VarString) {
    auto encoded=planb::encode(answer[page]);*dlen=encoded.size();memcpy(data,encoded.data(),*dlen);
    header[2]=type;header[3]=name;header[4]=index;
  } else if(type==VarTypes82::VarReal && (name=='S'||name=='E'||name=='N')) {
    int value=name=='S'?status:name=='E'?error:answer.size();
    *dlen=TIVar::longToReal8x(value,data,model);header[2]=type;header[3]=name;
  } else return -1;
  TIVar::intToSizeWord(*dlen,header);*hlen=13;return 0;
}
void setup() {
  Serial.begin(115200);results=xQueueCreate(1,sizeof(Result));
  if(!results){Serial.println("QUEUE FAILED");while(true)delay(1000);}
#ifndef PLANB_SELFTEST_MS
  cbl.setLines(TIP,RING);cbl.resetLines();
  cbl.setupCallbacks(header,data,sizeof(data),received,requested);
#endif
  WiFi.mode(WIFI_STA);Serial.println("AI TUTOR - NOT FOR EXAMS - C3 READY");
#ifdef PLANB_SELFTEST_MS
  Serial.println("SELFTEST BUILD - NO TI LINK - NOT FOR USE");
#endif
}
void loop() {
  Result result;
  if(xQueueReceive(results,&result,0)==pdTRUE) {
    if(result.ok) {answer=planb::pages(result.text);page=0;status=1;error=0;command=-1;argument=false;}
    else finish(result.text,true);
#ifdef PLANB_SELFTEST_MS
    Serial.printf("SELFTEST RESULT ok=%d error=%d pages=%u first=\"%.40s\"\n",result.ok,error,unsigned(answer.size()),answer[0].c_str());
#endif
  }
#ifdef PLANB_SELFTEST_MS
  // Opt-in bench build only (-DPLANB_SELFTEST_MS=...): no GPIO4/5 setup; injects the state a TI
  // C=2 + Str0 would leave, so the real worker() path runs without a calculator.
  static uint32_t lastSelftest=0;
  if(status && command<0 && millis()-lastSelftest>=PLANB_SELFTEST_MS) {
    lastSelftest=millis();question="SOLVE X^2+2*X-3=0";command=2;argument=true;status=0;error=0;
    Serial.println("SELFTEST QUESTION");
  }
#endif
  if(command==2 && argument) {
    command=-1;
    // Single core: scheduler yields in network waits, link remains in loop task.
    if(xTaskCreate(worker,"planb-http",8192,nullptr,1,nullptr)!=pdPASS)finish("TASK FAILED",true);
  }
  if(command>=0 && !argument && millis()-commandStarted>10000)finish("INPUT TIMEOUT",true);
#ifndef PLANB_SELFTEST_MS
  cbl.eventLoopTick(true);
#endif
  delay(1);
}
