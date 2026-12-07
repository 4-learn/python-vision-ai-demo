// Action 1-6：一樣的程式，只換 config.h 的網址（https 自動加密）
#include "config.h"
#include "cam_box.h"

void setup() {
  Serial.begin(115200);
  delay(1000);
  if (!camera_start()) return;
  Serial.printf("[wifi] 連線到 %s", WIFI_SSID);
  if (!wifi_start(WIFI_SSID, WIFI_PASS, 20)) {
    Serial.println("[wifi] 連不上：檢查 config.h 的 WIFI_SSID、WIFI_PASS；只能 2.4 GHz");
    return;
  }
  Serial.print("[wifi] IP: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {          // 還沒連上 Wi-Fi：先連，不要送
    Serial.printf("[wifi] 連不上 %s，重試中…（只能 2.4 GHz、密碼要對）\n", WIFI_SSID);
    wifi_start(WIFI_SSID, WIFI_PASS, 10);
    return;
  }
  camera_fb_t *fb = take_photo();
  int code = send_photo(fb, SERVER_URL, CAMERA_ID, API_KEY);
  Serial.printf("[cam] POST %s -> %d\n", SERVER_URL, code);
  if (code == -1) {                            // 連不到 server：印出兩邊的 IP 對照
    Serial.print("[wifi] 我的 IP：");
    Serial.print(WiFi.localIP());
    Serial.println("，前三段要和 SERVER_URL 一樣（同一個網路）");
  }
  give_back(fb);
  delay(SEND_EVERY_MS);
}
