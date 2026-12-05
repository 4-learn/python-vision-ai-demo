"""Action 2-4：server 只收照片、放進 RabbitMQ，馬上回應；偵測交給 worker.py。

執行（在 repo 根目錄；RabbitMQ 要先 docker run）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir corpses/a2-4 main:app --port 8000
    終端機 3：python corpses/a2-4/worker.py 0
    終端機 4：python fake_cam.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/、config.py

from fastapi import FastAPI, Body, Header
from fastapi.concurrency import run_in_threadpool

from tools import mq

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(data: bytes = Body(media_type="image/jpeg"),
                 x_camera_id: str = Header(""),
                 x_sec: float = Header(0)):
    photo = mq.pack(x_camera_id, x_sec, data)
    await run_in_threadpool(mq.publish, photo, x_camera_id)    # 同一台攝影機 → 同一條 queue
    return {"queued": True}
