"""Action 5-4：假裝壞人，對 server 送 7 種請求，看每一種被擋在哪一關。

執行（在 repo 根目錄；corpses/a5-4 的 server 要先開）：
    python corpses/a5-4/attack.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import time

import requests

import config
from tools import cam
from tools.paths import VIDEO

URL = config.SERVER + "/upload"
good = next(cam.read_video(VIDEO, every=90, size=(320, 180)))[1]    # 一張正常的小照片


def send(name, data, key="k-cam01-7f3a", camera="cam-01", ctype="image/jpeg"):
    headers = {"Content-Type": ctype, "X-Camera-Id": camera, "X-API-Key": key}
    code = requests.post(URL, data=data, headers=headers, timeout=10).status_code
    print(name.ljust(26), "→", code)
    return code


codes = []
time.sleep(1.1)
codes.append(send("1. 正常的照片", good))
codes.append(send("2. 沒有鑰匙", good, key=""))
codes.append(send("3. 拿 cam-02 的鑰匙冒充", good, key="k-cam02-91c4"))
codes.append(send("4. 超大檔案（1 MB）", b"\xff\xd8" + b"0" * 1024 * 1024))
codes.append(send("5. 傳文字檔", b"hello", ctype="text/plain"))
codes.append(send("6. 假的 JPEG", b"<?php evil ?>"))
time.sleep(1.1)
burst = [send("7. 一秒送 8 張（第" + str(i + 1) + "張）", good) for i in range(8)]
codes.append(burst[-1])
print("結果：", " ".join(str(c) for c in codes))
