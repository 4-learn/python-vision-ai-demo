"""黑盒子：假攝影機用的工具。

    read_video(path, every=3, size=None)   讀影片，每 every 格給你 (第幾秒, JPEG bytes)
    send_photo(url, camera, sec, jpg)      POST 一張照片給 server，回傳狀態碼（連不上是 -1）
"""
import cv2
import requests


def read_video(path, every=3, size=None, quality=90):
    """讀影片，每 every 格取 1 格，壓成 JPEG。size=(寬, 高) 會先縮小（假裝 ESP32 的解析度）。"""
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i % every == 0:
            if size:
                frame = cv2.resize(frame, size)
            ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
            yield round(i / fps, 1), buf.tobytes()
        i = i + 1
    cap.release()


def send_photo(url, camera, sec, jpg, api_key="dev-device", timeout=10):
    """和 ESP32 送一模一樣的東西：body 是整張 JPEG，header 帶哪一台、第幾秒。"""
    headers = {"Content-Type": "image/jpeg", "X-Camera-Id": camera,
               "X-Sec": str(sec), "X-API-Key": api_key}
    try:
        r = requests.post(url, data=jpg, headers=headers, timeout=timeout)
    except requests.exceptions.RequestException:
        return -1
    return r.status_code
