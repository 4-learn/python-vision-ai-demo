// Action 1-1：板子會說話
void setup() {
  Serial.begin(115200);    // 說話的速度：監控視窗也要選 115200
  delay(1000);
  Serial.println("[cam] boot ok");
  Serial.print("[cam] psram = ");
  Serial.println(ESP.getPsramSize());
}

void loop() {
  Serial.println("[cam] alive");
  delay(2000);             // 每 2 秒說一次
}
