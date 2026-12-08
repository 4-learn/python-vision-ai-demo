"""Action 5-4：隧道網址是公開的，誰都能送 → server 門口加五道檢查。

    1. 沒鑰匙、鑰匙不對（不是這台攝影機的）      → 401
    2. 照片太大（> 200 KB）                        → 413
    3. Content-Type 不是 image/jpeg               → 415
    4. 同一台一秒送超過 5 張                        → 429
    5. 內容不是 JPEG（開頭不是 FF D8）              → 400
執行（在 repo 根目錄）：
    python -m uvicorn --app-dir story/a5-4 main:app --port 8000
    python story/a5-4/attack.py
"""
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))
sys.path.append(str(Path(__file__).resolve().parent))

from fastapi import FastAPI, Header, HTTPException, Request

from keys import KEYS

app = FastAPI()
MAX_BYTES = 200 * 1024
PER_SECOND = 5
recent = {}          # {攝影機: [最近送來的時間, …]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(request: Request,
                 x_camera_id: str = Header(""),
                 x_api_key: str = Header(""),
                 content_type: str = Header("")):
    # 1. 鑰匙：要是「這一台」的鑰匙
    if KEYS.get(x_camera_id) != x_api_key:
        raise HTTPException(status_code=401, detail="鑰匙不對")
    # 2. 太大：先看 Content-Length，不用整張讀進來
    if int(request.headers.get("content-length", 0)) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="照片太大")
    # 3. 不是照片
    if content_type != "image/jpeg":
        raise HTTPException(status_code=415, detail="只收 image/jpeg")
    # 4. 送太快
    now = time.time()
    times = [t for t in recent.get(x_camera_id, []) if now - t < 1]
    if len(times) >= PER_SECOND:
        raise HTTPException(status_code=429, detail="一秒最多 5 張")
    times.append(now)
    recent[x_camera_id] = times
    # 5. 真的是 JPEG 嗎：JPEG 檔一定是 FF D8 開頭
    data = await request.body()
    if not data.startswith(b"\xff\xd8"):
        raise HTTPException(status_code=400, detail="不是 JPEG")
    return {"ok": True, "bytes": len(data)}
