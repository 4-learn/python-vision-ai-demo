"""Action 5-2：ESP32 掛了沒人知道：平台安靜，不代表沒事。

兩台假攝影機每 2 秒送一次心跳；cam-02 跑到第 6 秒就「掛掉」（不再送）。
watch() 每 2 秒問平台一次 /cameras：哪一台超過 10 秒沒心跳，就送一筆 camera_offline（只送一次）。
執行（在 repo 根目錄；平台要先開）：
    python story/a5-2/watch_cameras.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 config.py

import threading
import time

import requests

import config

HEADERS = {"X-API-Key": "dev-device"}


def camera(name, die_at):
    """假攝影機：每 2 秒送一次心跳，die_at 秒之後就不送了（掛掉）。"""
    start = time.time()
    while time.time() - start < 24:
        if die_at is None or time.time() - start < die_at:
            requests.post(config.PLATFORM + "/heartbeat", json={"camera": name}, headers=HEADERS, timeout=5)
        time.sleep(2)


def watch(seconds):
    reported = set()
    start = time.time()
    while time.time() - start < seconds:
        status = requests.get(config.PLATFORM + "/cameras", timeout=5).json()
        for cam, s in status.items():
            if s["offline"] and cam not in reported:
                reported.add(cam)
                print(round(time.time() - start), "秒：", cam, "已經", s["seconds_ago"], "秒沒心跳 → camera_offline")
        time.sleep(2)
    return reported


threading.Thread(target=camera, args=("cam-01", None), daemon=True).start()
threading.Thread(target=camera, args=("cam-02", 6), daemon=True).start()
offline = watch(22)
print("離線的攝影機：", sorted(offline))
print("平台看到的：", requests.get(config.PLATFORM + "/cameras").json())
