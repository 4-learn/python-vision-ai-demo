"""Action 2-7（綜合）：全班的攝影機一起送也不卡。

    ESP32／fake_cam → async server（只放 queue）→ RabbitMQ（每個 worker 一條）
                    → worker × 2（ONNX）→ 舊平台 → 判斷器

執行（在 repo 根目錄；config.py 的 WORKERS = 2；先跑 story/a2-6/export_onnx.py）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir corpses/a2-7-extra/2 main:app --host 0.0.0.0 --port 8000
    終端機 3：python corpses/a2-7-extra/2/worker.py 0
    終端機 4：python corpses/a2-7-extra/2/worker.py 1
    再讓攝影機送：ESP32，或 python fake_cam.py cam-01 和 python fake_cam.py cam-04
教師驗收：python tests/check.py corpses/a2-7-extra/2 --workers 2 --cameras cam-01 cam-04 --onnx
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))   # 找得到 tools/、config.py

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
