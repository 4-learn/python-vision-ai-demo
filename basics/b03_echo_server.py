"""basics 03（server）：收到什麼就說什麼。給 b03_requests.py 練習送東西用。

執行（在 repo 根目錄，終端機 1）：
    python -m uvicorn --app-dir basics b03_echo_server:app --port 8000
"""
from fastapi import FastAPI, Body, Header

app = FastAPI()


@app.post("/echo")
def echo(data: bytes = Body(media_type="application/octet-stream"),
         x_camera_id: str = Header(""),
         content_type: str = Header("")):
    return {"收到幾個 bytes": len(data), "前 4 個": data[:4].hex(" "),
            "X-Camera-Id": x_camera_id, "Content-Type": content_type}
