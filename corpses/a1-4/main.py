"""Action 1-4：收照片的 server（只收、存檔）。

執行（在 repo 根目錄）：
    python -m uvicorn --app-dir corpses/a1-4 main:app --host 0.0.0.0 --port 8000
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

from fastapi import FastAPI, Header, UploadFile

from tools import photo

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
def upload(file: UploadFile,
           x_camera_id: str = Header("")):
    data = file.file.read()
    path = photo.save(x_camera_id, data)
    print("收到", x_camera_id, len(data), "bytes")
    return {"saved": path, "bytes": len(data)}
