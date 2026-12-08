"""用影片假裝攝影機，送的東西和 ESP32 一模一樣。每次結果都一樣：對答案用這個。

執行（在 repo 根目錄，server 要先開）：
    python fake_cam.py
    python fake_cam.py cam-02          # 換一個攝影機名稱
    python fake_cam.py cam-02 story/my/cam-01.mp4   # 改送自己 ESP32 錄的影片（1-4 record_video.py 做的）
"""
import os
import sys
import time

import config
from tools import cam
from tools.paths import VIDEO

URL = config.SERVER + "/upload"
FPS = float(os.environ.get("CAM_FPS", "0"))     # 0＝能多快就多快（Action 1～4）
CAMERA = "cam-99"
if len(sys.argv) > 1:
    CAMERA = sys.argv[1]
if len(sys.argv) > 2:
    VIDEO = sys.argv[2]
EVERY = 3 if str(VIDEO).endswith("helmet.mp4") else 1   # 自己錄的影片一秒只有 2～3 張：每張都送

count = 0
for sec, jpg in cam.read_video(VIDEO, every=EVERY):
    if FPS > 0:
        time.sleep(1 / FPS)            # Action 5：像真的攝影機，一秒只送 FPS 張（server 有限速）
    code = cam.send_photo(URL, CAMERA, sec, jpg)
    print(sec, "秒 →", code)
    count = count + 1
print("共送", count, "張")
