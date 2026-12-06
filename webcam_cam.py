"""有筆電鏡頭的人用這個：用鏡頭當攝影機，送的東西和 ESP32 一模一樣。

執行（在 repo 根目錄，server 要先開）：
    python webcam_cam.py                  # 鏡頭 0，攝影機名稱 cam-web
    python webcam_cam.py cam-amy 1        # 換名稱、換鏡頭號碼
    python webcam_cam.py cam-web 0 30     # 只拍 30 秒就停
Ctrl+C 停止。
"""
import sys

import config
from tools import cam

URL = config.SERVER + "/upload"
CAMERA = "cam-web"
INDEX = 0
if len(sys.argv) > 1:
    CAMERA = sys.argv[1]
if len(sys.argv) > 2:
    INDEX = int(sys.argv[2])
SECONDS = None
if len(sys.argv) > 3:
    SECONDS = int(sys.argv[3])

count = 0
for sec, jpg in cam.read_webcam(INDEX, every_sec=0.1, seconds=SECONDS):
    code = cam.send_photo(URL, CAMERA, sec, jpg)
    print(sec, "秒 →", code)
    count = count + 1
print("共送", count, "張")
