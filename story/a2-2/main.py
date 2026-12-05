"""Action 2-2：async def＋推論丟到 threadpool，/health 不會被卡住。

執行（在 repo 根目錄）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir story/a2-2 main:app --port 8000
    終端機 3：python race.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/、config.py

from fastapi import FastAPI, Body, Header
from fastapi.concurrency import run_in_threadpool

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
async def upload(data: bytes = Body(media_type="image/jpeg"),
                 x_camera_id: str = Header(""),
                 x_sec: float = Header(0)):
    image = photo.decode(data)
    conf = await run_in_threadpool(detect.find_heads, model, image)   # 慢的事丟給別的執行緒
    if conf == 0:
        return {"head": False}
    duration = timer.update(x_camera_id, x_sec)
    event = alert.make_event(x_camera_id, x_sec, conf, duration)
    status = await run_in_threadpool(alert.send, config.PLATFORM, event)   # 等網路也是慢的事
    return {"head": True, "alert_status": status}
