"""Action 2-5：開兩個 worker。程式和 2-4 一樣，重點在 publish 的第二個參數：

    mq.publish(photo, x_camera_id)  → 同一台攝影機的照片，永遠進同一條 queue（同一個 worker）
    每個 worker 有自己的 Timer，同一台攝影機要一直給同一個 worker，持續秒數才算得對

執行（在 repo 根目錄；config.py 的 WORKERS = 2）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir story/a2-5 main:app --port 8000
    終端機 3：python story/a2-5/worker.py 0
    終端機 4：python story/a2-5/worker.py 1
    終端機 5：python fake_cam.py cam-01      終端機 6：python fake_cam.py cam-04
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
