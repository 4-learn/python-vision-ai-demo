"""Action 2：很多台攝影機一起送，量兩件事。

    1. 每張照片等多久才拿到回應
    2. 同一時間，一直打 /health：
         要等多久（server 卡住的話，連最簡單的網頁都要等）
         它說「這一刻有幾張在排隊或偵測」：卡住的 server 只有閒下來才回得了，所以永遠看到 0

執行（在 repo 根目錄，server 要開著）：
    python race.py            # 4 台一起送
    python race.py 8          # 8 台
"""
import sys
import threading
import time

import requests

import config
from tools import cam
from tools.paths import VIDEO

CAMERAS = 4
if len(sys.argv) > 1:
    CAMERAS = int(sys.argv[1])
PHOTOS = 10                         # 每台送幾張

jpgs = []
for sec, jpg in cam.read_video(VIDEO, every=9):
    jpgs.append((sec, jpg))
    if len(jpgs) == PHOTOS:
        break

upload_waits = []
health_waits = []
seen_busy = []
running = True


def one_camera(name):
    for sec, jpg in jpgs:
        t0 = time.time()
        cam.send_photo(config.SERVER + "/upload", name, sec, jpg, timeout=300)
        upload_waits.append(time.time() - t0)


def ask_health():
    while running:
        t0 = time.time()
        r = requests.get(config.SERVER + "/health", timeout=300)
        health_waits.append(time.time() - t0)
        seen_busy.append(r.json().get("detecting", 0))
        time.sleep(0.2)


start = time.time()
checker = threading.Thread(target=ask_health)
checker.start()
workers = []
for i in range(CAMERAS):
    t = threading.Thread(target=one_camera, args=("race-" + str(i),))
    workers.append(t)
    t.start()
for t in workers:
    t.join()
running = False
checker.join()

print(CAMERAS, "台 ×", PHOTOS, "張，全部送完", round(time.time() - start, 1), "秒")
print("每張照片平均等", round(sum(upload_waits) / len(upload_waits), 2), "秒")
print("/health 最久等", round(max(health_waits), 2), "秒")
print("/health 看到在排隊或偵測：最多", max(seen_busy), "張")
