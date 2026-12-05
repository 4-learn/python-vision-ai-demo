// Action 1-3：連上 Wi-Fi
#include <WiFi.h>
#include "config.h"   // WIFI_SSID、WIFI_PASS

void setup() {
  Serial.begin(115200);
  delay(1000);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("[wifi] IP: ");
  Serial.println(WiFi.localIP());
}

void loop() {}
