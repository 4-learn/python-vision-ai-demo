"""Action 1 收尾：1、2、4、8 台假攝影機一起送，量每張平均要等多久。

執行（在 repo 根目錄，Action 1-7 的平台和 server 要開著）：
    python load_test.py
"""
import threading
import time

import config
from tools import cam
from tools.paths import VIDEO

URL = config.SERVER + "/upload"
PHOTOS = 12                       # 每台送幾張


def one_camera(name, waits):
    """一台假攝影機：送 PHOTOS 張，記下每張等了幾秒。"""
    count = 0
    for sec, jpg in cam.read_video(VIDEO, every=9):
        t0 = time.time()
        cam.send_photo(URL, name, sec, jpg, timeout=120)
        waits.append(time.time() - t0)
        count = count + 1
        if count == PHOTOS:
            break


print("台數  每張平均等幾秒")
for n in [1, 2, 4, 8]:
    waits = []
    workers = []
    for i in range(n):
        t = threading.Thread(target=one_camera, args=(f"load-{n}-{i}", waits))
        workers.append(t)
        t.start()
    for t in workers:
        t.join()
    print(f"{n:>3}     {sum(waits) / len(waits):.2f}")
