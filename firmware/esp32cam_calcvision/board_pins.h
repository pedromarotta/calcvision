// Classic AI-Thinker ESP32-CAM / OV2640, NOT ESP32-S3.
// Espressif CameraWebServer camera_pins.h CAMERA_MODEL_AI_THINKER.
#pragma once
#if !defined(CONFIG_IDF_TARGET_ESP32) && !defined(CALCVISION_NATIVE_TEST)
#error "Use classic ESP32 esp32:esp32:esp32cam, not S3/C3"
#endif
#define PWDN_GPIO_NUM 32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 0
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27
#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 21
#define Y4_GPIO_NUM 19
#define Y3_GPIO_NUM 18
#define Y2_GPIO_NUM 5
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22
// SD socket MUST remain empty. No SD initialization in this port.
// Neither pin conflicts with camera, PSRAM, flash, boot straps or CAM-MB UART.
// Open-drain level translation + common ground required; measure TI voltage first.
#define LINK_TIP_PIN 13
#define LINK_RING_PIN 14
#define STATUS_LED_PIN -1
static_assert(LINK_TIP_PIN != LINK_RING_PIN, "TI lines must be distinct");
