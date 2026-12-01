// Camera + link-port pins. Pick ONE board below (default: XIAO ESP32S3 Sense).
#pragma once

#if !defined(BOARD_XIAO_ESP32S3_SENSE) && !defined(BOARD_FREENOVE_ESP32S3_CAM)
#define BOARD_XIAO_ESP32S3_SENSE
#endif

#if defined(BOARD_XIAO_ESP32S3_SENSE)
// Seeed Studio XIAO ESP32S3 Sense (OV2640 / OV3660 on the B2B camera board, 8 MB PSRAM).
// Pin map from Seeed's camera example (camera_pins.h, CAMERA_MODEL_XIAO_ESP32S3).
#define PWDN_GPIO_NUM  -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM  10
#define SIOD_GPIO_NUM  40
#define SIOC_GPIO_NUM  39
#define Y9_GPIO_NUM    48
#define Y8_GPIO_NUM    11
#define Y7_GPIO_NUM    12
#define Y6_GPIO_NUM    14
#define Y5_GPIO_NUM    16
#define Y4_GPIO_NUM    18
#define Y3_GPIO_NUM    17
#define Y2_GPIO_NUM    15
#define VSYNC_GPIO_NUM 38
#define HREF_GPIO_NUM  47
#define PCLK_GPIO_NUM  13
// TI link port through the level shifter (see docs/wiring.md).
#define LINK_TIP_PIN   1   // D0  -> tip  (red wire)
#define LINK_RING_PIN  2   // D1  -> ring (white wire)
#define STATUS_LED_PIN 21  // on-board user LED (active low)

#elif defined(BOARD_FREENOVE_ESP32S3_CAM)
// Freenove ESP32-S3-WROOM CAM (same camera wiring as Espressif ESP32-S3-EYE).
#define PWDN_GPIO_NUM  -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM  15
#define SIOD_GPIO_NUM  4
#define SIOC_GPIO_NUM  5
#define Y9_GPIO_NUM    16
#define Y8_GPIO_NUM    17
#define Y7_GPIO_NUM    18
#define Y6_GPIO_NUM    12
#define Y5_GPIO_NUM    10
#define Y4_GPIO_NUM    8
#define Y3_GPIO_NUM    9
#define Y2_GPIO_NUM    11
#define VSYNC_GPIO_NUM 6
#define HREF_GPIO_NUM  7
#define PCLK_GPIO_NUM  13
#define LINK_TIP_PIN   1
#define LINK_RING_PIN  2
#define STATUS_LED_PIN 2   // shares GPIO2 on some revisions: set -1 if the link misbehaves
#endif
