"""Action 2-1：Action 1 的 server 原封不動（def），先量「卡在哪」。

執行（在 repo 根目錄）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir story/a2-1 main:app --port 8000
    終端機 3：python race.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/、config.py

from fastapi import FastAPI, Body, Header

from tools import photo, detect, track, alert
from tools.paths import MODEL
import config

app = FastAPI()
model = detect.load_model(MODEL)
timer = track.Timer()


@app.get("/health")
def health():
    return {"status": "ok", "detecting": detect.busy()}   # 這一刻有幾張正在偵測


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
    status = alert.send(config.PLATFORM, event)
    return {"head": True, "alert_status": status}
