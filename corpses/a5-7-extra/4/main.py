"""Action 5-7（綜合）：上線版：全部串起來。

    攝影機（每台自己的鑰匙）→ server 門口五道檢查（5-4）→ 依 X-Line 放進 queue（3-7、4-7）
                             → 每收一張就幫這台送心跳給平台（5-2）
    worker：壞照片 reject 到 photos.dead（5-3）→ 平台用 PostgreSQL（5-1）→ 看板確認／誤報（5-5）

執行（在 repo 根目錄；RabbitMQ、PostgreSQL 都要開著）：
    終端機 1：DB_URL=postgresql://vision:vision@localhost:5433/vision python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir corpses/a5-7-extra/4 main:app --host 0.0.0.0 --port 8000
    終端機 3：python corpses/a5-7-extra/4/helmet_worker.py
    終端機 4：python corpses/a5-7-extra/4/care_worker.py
    再送照片（每台自己的鑰匙；一秒送幾張 CAM_FPS，server 限速一秒 5 張）：
        CAM_KEY=k-cam01-7f3a CAM_FPS=4 python fake_cam.py cam-01
        CAM_KEY=k-rooma-2b8e CAM_FPS=2 python fake_care_cam.py room-a fall
教師驗收：python tests/check.py corpses/a5-7-extra/4 --prod
"""
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))   # 找得到 tools/、config.py
sys.path.append(str(Path(__file__).resolve().parent))      # 找得到 keys.py

import requests
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

import config
from keys import KEYS
from tools import mq

app = FastAPI()
LINES = ("helmet", "defect", "care")
MAX_BYTES = 200 * 1024
PER_SECOND = 1
recent = {}


@app.get("/health")
def health():
    return {"status": "ok"}


def heartbeat(camera):
    try:
        requests.post(config.PLATFORM + "/heartbeat", json={"camera": camera},
                      headers={"X-API-Key": "dev-device"}, timeout=2)
    except requests.exceptions.RequestException:
        pass                                   # 平台暫時連不上：照片照樣收


@app.post("/upload")
async def upload(request: Request,
                 x_camera_id: str = Header(""),
                 x_api_key: str = Header(""),
                 x_sec: float = Header(0),
                 x_line: str = Header("helmet"),
                 content_type: str = Header("")):
    if KEYS.get(x_camera_id) != x_api_key:
        raise HTTPException(status_code=401, detail="鑰匙不對")
    if int(request.headers.get("content-length", 0)) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="照片太大")
    if content_type != "image/jpeg":
        raise HTTPException(status_code=415, detail="只收 image/jpeg")
    now = time.time()
    times = [t for t in recent.get(x_camera_id, []) if now - t < 1]
    if len(times) >= PER_SECOND:
        raise HTTPException(status_code=429, detail="一秒最多 5 張")
    times.append(now)
    recent[x_camera_id] = times
    data = await request.body()
    if not data.startswith(b"\xff\xd8"):
        raise HTTPException(status_code=400, detail="不是 JPEG")
    if x_line not in LINES:
        raise HTTPException(status_code=400, detail="不認得的產線")
    await run_in_threadpool(mq.publish_line, mq.pack(x_camera_id, x_sec, data), x_line)
    await run_in_threadpool(heartbeat, x_camera_id)
    return {"queued": True, "line": x_line}
