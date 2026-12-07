"""Action 3-7：產線上的檢查攝影機（假的）：把瑕疵資料集考試那份的照片，一張一張送給 server。

固定送 50 張：沒瑕疵的 25 張＋有瑕疵的前 25 張（每次都一樣，才能對答案）。
執行（在 repo 根目錄，server 要先開）：
    python fake_defect_cam.py
    python fake_defect_cam.py line-b       # 換一個攝影機名稱
"""
import sys

import config
from tools import cam, dataset

URL = config.SERVER + "/upload"
CAMERA = "line-a"
if len(sys.argv) > 1:
    CAMERA = sys.argv[1]

dataset.download()
ok, ng = dataset.ok_ng("test")
photos = ok[:25] + ng[:25]

count = 0
for i, path in enumerate(photos):
    sec = round(i * 0.5, 1)
    code = cam.send_photo(URL, CAMERA, sec, path.read_bytes(), line="defect")
    print(sec, "秒", path.name[:20], "→", code)
    count = count + 1
print("共送", count, "張")
