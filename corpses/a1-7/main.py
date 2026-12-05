"""Action 1-7（綜合）：收照片 → YOLO 找 head → 持續秒數 → 送舊平台。

執行（在 repo 根目錄）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir corpses/a1-7 main:app --host 0.0.0.0 --port 8000
    終端機 3：python fake_cam.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

from fastapi import FastAPI, Body, Header

from tools import photo, detect, alert
import my_track as track      # 這一具：Timer 在同一個資料夾
from tools.paths import MODEL
import config

PLATFORM = config.PLATFORM     # 舊平台（port 在 config.py）
app = FastAPI()
model = detect.load_model(MODEL)
timer = track.Timer()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
def upload(data: bytes = Body(media_type="image/jpeg"),
           x_camera_id: str = Header(""),
           x_sec: float = Header(0)):
    image = photo.decode(data)
    conf = detect.find_heads(model, image)
    if conf == 0:
        return {"head": False}
    duration = timer.update(x_camera_id, x_sec)
    event = alert.make_event(x_camera_id, x_sec, conf, duration)
    status = alert.send(PLATFORM, event)
    print(x_sec, "秒，持續", duration, "秒 →", status)
    return {"head": True, "alert_status": status}
