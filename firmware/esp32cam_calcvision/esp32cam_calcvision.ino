// Adapted from ../esp32s3_calcvision/esp32s3_calcvision.ino; see README.md.
// CalcVision: an AI study tutor for the TI-84 Plus.
//
// The calculator program AITUTOR sends commands over the 2.5 mm link port
// (TI-BASIC Send(/Get(, i.e. the CBL2 protocol, handled by ArTICL). On SNAP
// this board takes a photo, asks a vision LLM for a short step-by-step
// solution, and serves it back page by page as TI strings.
// Protocol: docs/protocol.md. Wiring: docs/wiring.md.

#include <Arduino.h>
#include <CBL2.h>
#include <TIVar.h>
#include <WiFi.h>
#include <esp_camera.h>
#include <time.h>

#include <string>
#include <vector>

#include "board_pins.h"
#include "charset.h"
#include "formatter.h"
#include "llm.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#warning "secrets.h missing: copy secrets.h.example to secrets.h (placeholders used)"
#define WIFI_SSID "your-wifi"
#define WIFI_PASSWORD "your-password"
#define LLM_PROVIDER 2
#define LLM_API_KEY ""
#define LLM_MODEL ""
#endif

// ----------------------------------------------------------------- protocol
enum Cmd { CMD_SNAP = 1, CMD_PAGE = 2, CMD_PLOT = 4, CMD_BYE = 9 };
enum Reply { R_BUSY = 10, R_PAGE = 11, R_ERROR = 12, R_PLOT = 13, R_IDLE = 14 };
enum Stage { ST_IDLE = 0, ST_PHOTO = 1, ST_UPLOAD = 2, ST_THINK = 3, ST_FORMAT = 4, ST_DONE = 5, ST_ERROR = -1 };

static const bool LOWERCASE = false;  // single-byte uppercase tokens: proven over CBL Get(Str1)

// ----------------------------------------------------------------- link buffers
#define MAXDATALEN 1024
static CBL2 cbl;
static bool cameraReady = false;
static uint8_t header[16];
static uint8_t data[MAXDATALEN];

// ----------------------------------------------------------------- job state
struct Job {
  volatile int stage = ST_IDLE;
  uint32_t startedMs = 0;
  int width = 22;
  int lines = 8;
  cv::Pages pages;
  std::string plot;
  bool hasPlot = false;
  std::string error;
};
static Job job;
static SemaphoreHandle_t jobMutex;
static TaskHandle_t workerTask;

static int lastCmd[3] = {0, 0, 0};
static std::string pendingString;  // served to the next Get(Str1)

// ----------------------------------------------------------------- helpers
static long long realToLL(const uint8_t* r, Endpoint model) {
  // ArTICL REAL_82 (9-byte: sign, 0x80+exp, BCD) or REAL_85 (10-byte: sign, exp word 0xFC00+exp, BCD).
  bool is85 = TIVar::sizeOfReal(model) == 10;
  int exp = is85 ? (int)((r[1] | (r[2] << 8)) - 0xFC00) : (int)r[1] - 0x80;
  const uint8_t* m = r + (is85 ? 3 : 2);
  long long v = 0;
  for (int i = 0; i <= exp && i < 14; ++i) v = v * 10 + ((m[i >> 1] >> ((i & 1) ? 0 : 4)) & 0x0F);
  return (r[0] & 0x80) ? -v : v;
}

static void setStage(int s) { job.stage = s; }

static void failJob(const char* msg) {
  xSemaphoreTake(jobMutex, portMAX_DELAY);
  job.error = msg;
  job.stage = ST_ERROR;
  xSemaphoreGive(jobMutex);
}

// ----------------------------------------------------------------- camera
static bool cameraInit() {
  if (!psramFound()) return false;
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM;
  c.pin_d1 = Y3_GPIO_NUM;
  c.pin_d2 = Y4_GPIO_NUM;
  c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM;
  c.pin_d5 = Y7_GPIO_NUM;
  c.pin_d6 = Y8_GPIO_NUM;
  c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM;
  c.pin_pclk = PCLK_GPIO_NUM;
  c.pin_vsync = VSYNC_GPIO_NUM;
  c.pin_href = HREF_GPIO_NUM;
  c.pin_sccb_sda = SIOD_GPIO_NUM;
  c.pin_sccb_scl = SIOC_GPIO_NUM;
  c.pin_pwdn = PWDN_GPIO_NUM;
  c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = FRAMESIZE_SVGA;  // 800x600: readable text, ~40-90 KB JPEG
  c.jpeg_quality = 12;
  c.fb_count = 1;  // classic ESP32: conserve PSRAM
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  if (esp_camera_init(&c) != ESP_OK) return false;
  sensor_t* s = esp_camera_sensor_get();
  if (s) {
    s->set_sharpness(s, 1);
    s->set_contrast(s, 1);
  }
  return true;
}

// ----------------------------------------------------------------- worker (core 0)
static void solveOnce() {
  if (!cameraReady) return failJob("ERROR CAMERA INIT");
  setStage(ST_PHOTO);
  camera_fb_t* fb = esp_camera_fb_get();  // drop one stale frame for fresh exposure
  if (fb) esp_camera_fb_return(fb);
  fb = esp_camera_fb_get();
  if (!fb) return failJob("ERROR CAMERA");
  Serial.printf("[snap] %u bytes, %lu ms\n", fb->len, (unsigned long)(millis() - job.startedMs));

  if (WiFi.status() != WL_CONNECTED) {
    setStage(ST_UPLOAD);
    WiFi.reconnect();
    for (int i = 0; i < 100 && WiFi.status() != WL_CONNECTED; ++i) delay(100);
    if (WiFi.status() != WL_CONNECTED) {
      esp_camera_fb_return(fb);
      return failJob("ERROR NO WIFI");
    }
  }
  // Certificate validation requires valid wall-clock time; never disable TLS verification.
  struct tm now;
  if (!getLocalTime(&now, 10000)) {
    esp_camera_fb_return(fb);
    return failJob("ERROR CLOCK SYNC");
  }
  setStage(ST_THINK);
  LlmResult r = askVisionLlm(fb->buf, fb->len, LLM_PROVIDER, LLM_API_KEY, LLM_MODEL);
  esp_camera_fb_return(fb);
  Serial.printf("[llm] %s in %lu ms\n", r.ok ? "ok" : r.text.c_str(), (unsigned long)r.ms);
  if (!r.ok) return failJob(r.text.c_str());

  setStage(ST_FORMAT);
  cv::Pages pages;
  std::string plot;
  bool hasPlot = false;
  cv::formatAnswer(r.text.c_str(), job.width, job.lines, pages, plot, hasPlot);
  xSemaphoreTake(jobMutex, portMAX_DELAY);
  job.pages = pages;
  job.plot = plot;
  job.hasPlot = hasPlot;
  job.stage = ST_DONE;
  xSemaphoreGive(jobMutex);
  Serial.printf("[done] %u pages, total %lu ms\n", (unsigned)pages.size(),
                (unsigned long)(millis() - job.startedMs));
}

static void workerLoop(void*) {
  for (;;) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    solveOnce();
  }
}

// ----------------------------------------------------------------- CBL2 callbacks
// Calculator did Send(L1): a command list.
static int onGetAsCBL2(uint8_t type, enum Endpoint model, int datalen) {
  if (type != VarTypes82::VarRList && type != VarTypes82::VarURList &&
      type != VarTypes84PCSE::VarRList && type != VarTypes85::VarRList)
    return -1;
  if (datalen < 2) return -1;
  int n = TIVar::sizeWordToInt(&data[0]);
  int sz = TIVar::sizeOfReal(model);
  if (n < 1 || sz <= 0 || n > (datalen - 2) / sz) return -1;
  for (int i = 0; i < 3; ++i) lastCmd[i] = (i < n) ? (int)realToLL(&data[2 + i * sz], model) : 0;

  if (lastCmd[0] == CMD_SNAP && job.stage >= ST_PHOTO && job.stage <= ST_FORMAT) return 0;  // already busy
  if (lastCmd[0] == CMD_SNAP) {
    xSemaphoreTake(jobMutex, portMAX_DELAY);
    job.width = constrain(n > 1 ? lastCmd[1] : 22, 8, 32);
    job.lines = constrain(n > 2 ? lastCmd[2] : 8, 2, 12);
    job.pages.clear();
    job.hasPlot = false;
    job.error.clear();
    job.startedMs = millis();
    job.stage = ST_PHOTO;
    xSemaphoreGive(jobMutex);
    if (workerTask) xTaskNotifyGive(workerTask);
    else failJob("ERROR WORKER MEMORY");
  } else if (lastCmd[0] == CMD_BYE) {
    if (job.stage == ST_DONE || job.stage == ST_ERROR) job.stage = ST_IDLE;
  }
  return 0;
}

static int putList(const long long* vals, int n, enum Endpoint model, int* datalen) {
  int off = 2;
  TIVar::intToSizeWord(n, &data[0]);
  for (int i = 0; i < n; ++i) {
    int w = TIVar::longToReal8x(vals[i], &data[off], model);
    if (w < 0) return -1;
    off += w;
  }
  *datalen = off;
  TIVar::intToSizeWord(off, &header[0]);
  return 0;
}

// Calculator did Get(L1) (status) or Get(Str1) (payload).
static int onSendAsCBL2(uint8_t type, enum Endpoint model, int* headerlen, int* datalen,
                        data_callback* cb) {
  *cb = nullptr;
  if (type == VarTypes82::VarString) {
    size_t n = pendingString.size();
    if (n + 2 > MAXDATALEN) n = MAXDATALEN - 2;
    TIVar::intToSizeWord(n, &data[0]);
    memcpy(&data[2], pendingString.data(), n);
    *datalen = n + 2;
    TIVar::intToSizeWord(*datalen, &header[0]);
    return 0;
  }
  if (type != VarTypes82::VarRList && type != VarTypes85::VarRList &&
      type != VarTypes84PCSE::VarRList)
    return -1;

  long long st[4] = {R_IDLE, 0, 0, 0};
  pendingString.clear();
  xSemaphoreTake(jobMutex, portMAX_DELAY);
  int stage = job.stage;
  if (stage >= ST_PHOTO && stage <= ST_FORMAT) {
    st[0] = R_BUSY;
    st[1] = stage;
    st[2] = (millis() - job.startedMs) / 1000;
  } else if (stage == ST_ERROR) {
    std::string msg = job.error.substr(0, 40);
    cv::encodePage({msg}, msg.size(), false, pendingString);
    st[0] = R_ERROR;
    st[3] = msg.size();
  } else if (stage == ST_DONE && lastCmd[0] == CMD_PLOT) {
    int tokens = 0;
    st[0] = R_PLOT;
    if (job.hasPlot && cv::encodePlot(job.plot, pendingString, tokens)) {
      st[1] = 1;
      st[3] = tokens;
    } else {
      pendingString.clear();
    }
  } else if (stage == ST_DONE && !job.pages.empty()) {
    int total = job.pages.size();
    int page = lastCmd[0] == CMD_PAGE ? constrain(lastCmd[1], 1, total) : 1;
    const cv::Lines& lines = job.pages[page - 1];
    st[0] = R_PAGE;
    st[1] = page;
    st[2] = total;
    st[3] = cv::encodePage(lines, job.width, LOWERCASE, pendingString);
  }
  xSemaphoreGive(jobMutex);
  return putList(st, 4, model, datalen);
}

// ----------------------------------------------------------------- setup / loop
void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println("\nCalcVision AI tutor starting");
  jobMutex = xSemaphoreCreateMutex();
#if STATUS_LED_PIN >= 0
  pinMode(STATUS_LED_PIN, OUTPUT);
  digitalWrite(STATUS_LED_PIN, HIGH);
#endif

  cameraReady = cameraInit();
  if (!cameraReady) {
    Serial.println("camera init failed");
    job.error = "ERROR CAMERA INIT";
    job.stage = ST_ERROR;
  }

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);  // lower latency on the first request
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  configTime(0, 0, "pool.ntp.org", "time.nist.gov");

  // Link on core 1 (this loop); network + camera work on core 0.
  if (xTaskCreatePinnedToCore(workerLoop, "solve", 16384, nullptr, 1, &workerTask, 0) != pdPASS) {
    failJob("ERROR WORKER MEMORY");
  }

  cbl.setLines(LINK_TIP_PIN, LINK_RING_PIN);  // ArTICL setLines(tip=red, ring=white)
  cbl.resetLines();
  cbl.setupCallbacks(header, data, MAXDATALEN, onGetAsCBL2, onSendAsCBL2);
  Serial.println("ready: run AITUTOR on the calculator");
}

void loop() {
  int rval = cbl.eventLoopTick();
  if (rval && rval != ERR_READ_TIMEOUT) Serial.printf("link error %d\n", rval);
#if STATUS_LED_PIN >= 0
  digitalWrite(STATUS_LED_PIN, WiFi.status() == WL_CONNECTED ? LOW : HIGH);
#endif
}
