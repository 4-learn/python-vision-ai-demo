"""basics 21：HTTP 狀態碼：server 用一個數字告訴你「為什麼不收」

    raise HTTPException(status_code=401, detail="…")   FastAPI 拒絕的寫法（綜合 Workshop 2 學過 401）
執行（在 repo 根目錄）：
    python basics/b21_status_codes.py
"""
import warnings

from fastapi import FastAPI, Header, HTTPException, Request

warnings.filterwarnings("ignore")              # TestClient 的版本提醒，不影響使用
from fastapi.testclient import TestClient  # noqa: E402

app = FastAPI()


@app.post("/upload")
async def upload(request: Request, x_api_key: str = Header(""), content_type: str = Header("")):
    if x_api_key != "secret":
        raise HTTPException(status_code=401, detail="鑰匙不對")
    if int(request.headers.get("content-length", 0)) > 100:
        raise HTTPException(status_code=413, detail="太大")
    if content_type != "image/jpeg":
        raise HTTPException(status_code=415, detail="格式不對")
    data = await request.body()
    if not data.startswith(b"\xff\xd8"):
        raise HTTPException(status_code=400, detail="不是 JPEG")
    return {"ok": True}


client = TestClient(app)                 # 不用開 server，直接在程式裡呼叫（測試用）
tests = [("沒鑰匙", b"\xff\xd8", "", "image/jpeg"),
         ("太大", b"\xff\xd8" + b"0" * 200, "secret", "image/jpeg"),
         ("文字檔", b"hello", "secret", "text/plain"),
         ("假 JPEG", b"hello", "secret", "image/jpeg"),
         ("正常", b"\xff\xd8abc", "secret", "image/jpeg")]
for name, data, key, ctype in tests:
    r = client.post("/upload", content=data, headers={"X-API-Key": key, "Content-Type": ctype})
    print(name.ljust(6), "→", r.status_code, r.json())
