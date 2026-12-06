// cam_box.h：黑盒子，上課不用打開。
//
//   bool camera_start()                      照 config.h 的機型、解析度把相機開起來
//   camera_fb_t *take_photo()                拍一張 JPEG
//   void give_back(camera_fb_t *fb)          用完一定要還，不然拍幾張就沒空間
//   bool wifi_start(ssid, pass, seconds)     連 Wi-Fi，等到連上或超過秒數
//   int  send_photo(fb, url, camera_id, key) POST 照片；回傳狀態碼，連不上是 -1
//                                            網址開頭是 https 會自動改用加密連線
//
// 這份檔案會複製到每一個 sketch 資料夾（Arduino 只認同一個資料夾裡的 .h）。
#pragma once
#include <Arduino.h>
#include "esp_camera.h"
#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>

// ---- 腳位：config.h 選機型 ----
#if defined(CAMERA_MODEL_AI_THINKER)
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
#elif defined(CAMERA_MODEL_WROVER_KIT)
#define PWDN_GPIO_NUM -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 21
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27
#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 19
#define Y4_GPIO_NUM 18
#define Y3_GPIO_NUM 5
#define Y2_GPIO_NUM 4
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22
#elif defined(CAMERA_MODEL_ESP32S3_N16R8)
// ESP32-S3 N16R8 相機板（常見的 USB-C 款，腳位和 Espressif ESP32-S3-EYE 一樣）
// Arduino IDE：開發板選 ESP32S3 Dev Module、USB CDC On Boot = Enabled、PSRAM = OPI PSRAM、Flash Size = 16MB
#define PWDN_GPIO_NUM -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 15
#define SIOD_GPIO_NUM 4
#define SIOC_GPIO_NUM 5
#define Y9_GPIO_NUM 16
#define Y8_GPIO_NUM 17
#define Y7_GPIO_NUM 18
#define Y6_GPIO_NUM 12
#define Y5_GPIO_NUM 10
#define Y4_GPIO_NUM 8
#define Y3_GPIO_NUM 9
#define Y2_GPIO_NUM 11
#define VSYNC_GPIO_NUM 6
#define HREF_GPIO_NUM 7
#define PCLK_GPIO_NUM 13
#else
#error "config.h 要選一個機型，例如 #define CAMERA_MODEL_AI_THINKER 或 CAMERA_MODEL_ESP32S3_N16R8"
#endif

#ifndef FRAME_SIZE
#define FRAME_SIZE FRAMESIZE_VGA
#endif
#ifndef JPEG_QUALITY
#define JPEG_QUALITY 12
#endif

inline bool camera_start() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM; c.pin_d1 = Y3_GPIO_NUM; c.pin_d2 = Y4_GPIO_NUM; c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM; c.pin_d5 = Y7_GPIO_NUM; c.pin_d6 = Y8_GPIO_NUM; c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM; c.pin_pclk = PCLK_GPIO_NUM; c.pin_vsync = VSYNC_GPIO_NUM;
  c.pin_href = HREF_GPIO_NUM; c.pin_sccb_sda = SIOD_GPIO_NUM; c.pin_sccb_scl = SIOC_GPIO_NUM;
  c.pin_pwdn = PWDN_GPIO_NUM; c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = FRAME_SIZE;
  c.jpeg_quality = JPEG_QUALITY;
  c.fb_count = psramFound() ? 2 : 1;
  c.fb_location = psramFound() ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x\n", err);
    return false;
  }
  sensor_t *sensor = esp_camera_sensor_get();
  Serial.printf("[cam] sensor 0x%x, psram %d KB\n", sensor ? sensor->id.PID : 0, ESP.getPsramSize() / 1024);
  return true;
}

inline camera_fb_t *take_photo() { return esp_camera_fb_get(); }

inline void give_back(camera_fb_t *fb) {
  if (fb) esp_camera_fb_return(fb);
}

inline bool wifi_start(const char *ssid, const char *pass, int seconds) {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, pass);
  for (int i = 0; i < seconds * 2 && WiFi.status() != WL_CONNECTED; i++) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  return WiFi.status() == WL_CONNECTED;
}

inline int send_photo(camera_fb_t *fb, const char *url, const char *camera_id, const char *api_key) {
  if (!fb) return -1;
  HTTPClient http;
  WiFiClientSecure secure;
  bool ok;
  if (strncmp(url, "https", 5) == 0) {
    secure.setInsecure();          // 課堂先不驗憑證；上線篇再講
    ok = http.begin(secure, url);
  } else {
    ok = http.begin(url);
  }
  if (!ok) return -1;
  http.setTimeout(10000);
  http.addHeader("Content-Type", "image/jpeg");
  http.addHeader("X-Camera-Id", camera_id);
  http.addHeader("X-Sec", String(millis() / 1000.0, 1));
  http.addHeader("X-API-Key", api_key);
  int code = http.POST(fb->buf, fb->len);
  http.end();
  return code;
}
