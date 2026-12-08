"""basics 03（client）：requests 送東西給 server（fake_cam、ESP32 做的就是這件事）

    requests.post(網址, data=bytes, headers={…}, timeout=秒)
執行（在 repo 根目錄，終端機 2；終端機 1 先開 b03_echo_server）：
    python basics/b03_requests.py
"""
import requests

URL = "http://localhost:8000/echo"

# 1. 送一段文字（變成 bytes）
r = requests.post(URL, data="hello".encode(), timeout=5)
print("1.", r.status_code, r.json())

# 2. 送一張照片的 bytes，加上 headers（和 ESP32 一樣）
jpg = open("data/esp32/esp32_purple.jpg", "rb").read()
headers = {"Content-Type": "image/jpeg", "X-Camera-Id": "cam-01"}
r = requests.post(URL, data=jpg, headers=headers, timeout=5)
print("2.", r.status_code, r.json())

# 3. server 沒開會怎樣？
try:
    requests.post("http://localhost:8999/echo", data=b"x", timeout=2)
except requests.exceptions.ConnectionError:
    print("3. 連不上（ConnectionError）：server 沒開，或 port 打錯")
