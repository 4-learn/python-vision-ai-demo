"""Action 4-7：照護機構走廊的攝影機（假的）：把影片一秒 2 張送給 server（像 ESP32）。

    python fake_care_cam.py room-a fall         # fall.mp4：有人跌倒
    python fake_care_cam.py room-b shoelace     # shoelace.mp4：彎腰綁鞋帶（不該報警）
"""
import os
import sys
import time

import config
from tools import cam
from tools.paths import ROOT

URL = config.SERVER + "/upload"
FPS = float(os.environ.get("CAM_FPS", "0"))     # 0＝能多快就多快（Action 1～4）
CAMERA = "room-a"
VIDEO = "fall"
if len(sys.argv) > 1:
    CAMERA = sys.argv[1]
if len(sys.argv) > 2:
    VIDEO = sys.argv[2]

count = 0
for sec, jpg in cam.read_video(ROOT / "data" / "video" / (VIDEO + ".mp4"), every=12):
    if FPS > 0:
        time.sleep(1 / FPS)            # Action 5：像真的攝影機，一秒只送 FPS 張（server 有限速）
    code = cam.send_photo(URL, CAMERA, sec, jpg, line="care")
    print(sec, "秒 →", code)
    count = count + 1
print("共送", count, "張")
