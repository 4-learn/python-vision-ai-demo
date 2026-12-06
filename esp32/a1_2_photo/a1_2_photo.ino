// Action 1-2：拍一張
#include "config.h"    // 機型、解析度
#include "cam_box.h"   // 黑盒子

void setup() {
  Serial.begin(115200);
  delay(1000);
  if (!camera_start()) {
    Serial.println("[cam] init failed");
    return;
  }
  camera_fb_t *fb = take_photo();
  if (!fb) {
    Serial.println("[cam] capture failed");   // 相機開了，但拍不到
    return;
  }
  Serial.printf("[cam] %dx%d, %d KB\n", fb->width, fb->height, fb->len / 1024);
  give_back(fb);       // 用完一定要還
}

void loop() {}
