"""Action 3-7（綜合）：同一個 server、同一個 RabbitMQ，兩條產線。

    安全帽攝影機（X-Line 沒寫，或 helmet）→ photos.helmet → helmet_worker.py → 持續秒數 → 舊平台
    檢查攝影機  （X-Line: defect）         → photos.defect → defect_worker.py → 瑕疵事件 → 舊平台

執行（在 repo 根目錄；RabbitMQ 要開著；先跑 story/a3-6/train_defect.py 練好瑕疵模型）：
    終端機 1：python -m uvicorn --app-dir platform platform_db:app --port 8001
    終端機 2：python -m uvicorn --app-dir corpses/a3-7-extra/2 main:app --host 0.0.0.0 --port 8000
    終端機 3：python corpses/a3-7-extra/2/helmet_worker.py
    終端機 4：python corpses/a3-7-extra/2/defect_worker.py
    再送照片：python fake_cam.py cam-01   和   python fake_defect_cam.py line-a
教師驗收：python tests/check.py corpses/a3-7-extra/2 --lines
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/、config.py

from fastapi import FastAPI, Body, Header
from fastapi.concurrency import run_in_threadpool

from tools import mq

app = FastAPI()
LINES = ("helmet", "defect")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(data: bytes = Body(media_type="image/jpeg"),
                 x_camera_id: str = Header(""),
                 x_sec: float = Header(0),
                 x_line: str = Header("helmet")):          # 沒寫的（ESP32、fake_cam）都是安全帽線
    if x_line not in LINES:
        return {"queued": False, "error": "不認得的產線：" + x_line}
    photo = mq.pack(x_camera_id, x_sec, data)
    await run_in_threadpool(mq.publish_line, photo, x_line)   # routing key＝產線
    return {"queued": True, "line": x_line}
