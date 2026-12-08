"""黑盒子：攝影機那一端的工具（沒有 ESP32 的人用）。

    read_video(path, every=3, size=None)   讀影片，每 every 格給你 (第幾秒, JPEG bytes)
    read_webcam(index=0, every_sec=0.5)    讀筆電鏡頭，每 every_sec 秒給你 (第幾秒, JPEG bytes)
    send_photo(url, camera, sec, jpg)      POST 一張照片給 server，回傳狀態碼（連不上是 -1）

ESP32、webcam_cam.py、fake_cam.py 送的東西一模一樣：body 是整張 JPEG，header 帶哪一台、第幾秒。
"""
import os
import time

import cv2
import requests

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)   # 找不到鏡頭時不要印一大堆警告


def to_jpg(frame, size=None, quality=90):
    """一格畫面 → JPEG bytes。size=(寬, 高) 會先縮小（假裝 ESP32 的解析度）。"""
    if size:
        frame = cv2.resize(frame, size)
    ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return buf.tobytes()


def read_video(path, every=3, size=None, quality=90):
    """讀影片，每 every 格取 1 格，壓成 JPEG。"""
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i % every == 0:
            yield round(i / fps, 1), to_jpg(frame, size, quality)
        i = i + 1
    cap.release()


def read_webcam(index=0, every_sec=0.5, size=None, quality=90, seconds=None):
    """讀筆電鏡頭，每 every_sec 秒取 1 格，壓成 JPEG。seconds：拍幾秒就停（None＝一直拍）。"""
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        print("✗ 打不開鏡頭", index)
        print("  先跑 python webcam/a1_1_find.py 看有哪些號碼")
        print("  Mac：系統設定 → 隱私權與安全性 → 相機 → 打開「終端機」（或 VS Code），再重開終端機")
        print("  都沒有鏡頭：改用 python fake_cam.py（路線 C）")
        raise SystemExit(1)
    start = time.time()
    last = -every_sec
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            now = time.time() - start
            if seconds is not None and now > seconds:
                break
            if now - last >= every_sec:
                last = now
                yield round(now, 1), to_jpg(frame, size, quality)
    finally:
        cap.release()


def send_photo(url, camera, sec, jpg, api_key=None, timeout=10, line=None):
    """和 ESP32 送一模一樣的東西。line：Action 3-7 起，這張屬於哪條產線（helmet／defect）。"""
    if api_key is None:
        api_key = os.environ.get("CAM_KEY", "dev-device")    # Action 5：每台自己的鑰匙，用環境變數 CAM_KEY 給
    headers = {"Content-Type": "image/jpeg", "X-Camera-Id": camera,
               "X-Sec": str(sec), "X-API-Key": api_key}
    if line:
        headers["X-Line"] = line
    try:
        r = requests.post(url, data=jpg, headers=headers, timeout=timeout)
    except requests.exceptions.RequestException:
        return -1
    return r.status_code
