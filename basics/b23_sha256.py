"""basics 23：sha256 指紋：檔案差一個 byte，指紋就完全不一樣

    hashlib.sha256(bytes).hexdigest()    → 64 個字的指紋
執行（在 repo 根目錄）：
    python basics/b23_sha256.py
"""
import hashlib

a = b"helmet model v1"
b = b"helmet model v2"                     # 只差最後一個字
print("v1：", hashlib.sha256(a).hexdigest())
print("v2：", hashlib.sha256(b).hexdigest())
print("v1 再算一次一樣嗎？", hashlib.sha256(a).hexdigest() == hashlib.sha256(b"helmet model v1").hexdigest())

data = open("models/helmet-best.pt", "rb").read()
print("helmet-best.pt：", len(data), "bytes →", hashlib.sha256(data).hexdigest()[:16], "…")
print("只算檔名：", hashlib.sha256(b"models/helmet-best.pt").hexdigest()[:16], "… ← 和內容無關，換了模型也一樣")
