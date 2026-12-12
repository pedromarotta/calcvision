#pragma once
#include "Arduino.h"
constexpr int LEDC_CHANNEL_0=0,LEDC_TIMER_0=0,PIXFORMAT_JPEG=1,FRAMESIZE_SVGA=2,CAMERA_FB_IN_PSRAM=1,CAMERA_GRAB_LATEST=1,ESP_OK=0;
struct camera_config_t {int ledc_channel,ledc_timer,pin_d0,pin_d1,pin_d2,pin_d3,pin_d4,pin_d5,pin_d6,pin_d7,pin_xclk,pin_pclk,pin_vsync,pin_href,pin_sccb_sda,pin_sccb_scl,pin_pwdn,pin_reset,xclk_freq_hz,pixel_format,frame_size,jpeg_quality,fb_count,fb_location,grab_mode;};
inline camera_config_t capturedConfig;
inline int esp_camera_init(camera_config_t*c){capturedConfig=*c;return 0;}
struct sensor_t {void(*set_sharpness)(sensor_t*,int);void(*set_contrast)(sensor_t*,int);};
inline sensor_t* esp_camera_sensor_get(){return nullptr;}
struct camera_fb_t {uint8_t*buf;size_t len;};
inline uint8_t fakeJpeg[]={0xff,0xd8,0x01,0x02,0xff,0xd9};
inline camera_fb_t frame{fakeJpeg,sizeof(fakeJpeg)};
inline bool fakeCamera=true;
inline int acquired=0,released=0;
inline camera_fb_t* esp_camera_fb_get(){if(!fakeCamera)return nullptr;acquired++;return &frame;}
inline void esp_camera_fb_return(camera_fb_t*){released++;}
