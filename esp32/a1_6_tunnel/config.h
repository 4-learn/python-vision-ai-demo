// config.h：學生只改這一個檔
#pragma once
#define CAMERA_MODEL_ESP32S3_N16R8   // 這門課的 S3 板（N16R8）：決定相機腳位
// #define CAMERA_MODEL_AI_THINKER    // AI-Thinker ESP32-CAM 的話：改用這行

#define FRAME_SIZE   FRAMESIZE_VGA   // 640x480（Action 1-5 會比較）
#define JPEG_QUALITY 12              // 0～63，越小越清楚、越大檔

#define WIFI_SSID    "classroom-2g"  // 只能 2.4 GHz
#define WIFI_PASS    "********"
#define SERVER_URL    "https://xxxx.trycloudflare.com/upload"   // 換成 cloudflared 印出來的網址
#define CAMERA_ID     "cam-01"
#define API_KEY       "dev-device"
#define SEND_EVERY_MS 200      // 拍完等 0.2 秒再拍；config.py 的 GAP 要比「兩張的間隔」大
