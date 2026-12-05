// Action 1-6：一樣的程式，只換 config.h 的網址（https 自動加密）
#include "config.h"
#include "cam_box.h"

void setup() {
  Serial.begin(115200);
  delay(1000);
  if (!camera_start()) return;
  if (!wifi_start(WIFI_SSID, WIFI_PASS, 20)) {
    Serial.println("[wifi] 連不上");
    return;
  }
  Serial.print("[wifi] IP: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  camera_fb_t *fb = take_photo();
  int code = send_photo(fb, SERVER_URL, CAMERA_ID, API_KEY);
  Serial.printf("[cam] POST %s -> %d\n", SERVER_URL, code);
  give_back(fb);
  delay(SEND_EVERY_MS);
}
