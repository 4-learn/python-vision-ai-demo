"""Action 3-1：信心值為什麼掉？打開照片看。

ESP32 拍的照片偏紫：用數字看出來，不要只用眼睛看。
執行（在 repo 根目錄）：
    python story/a3-1/look_photo.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools import cam, look
from tools.paths import ROOT, VIDEO

# 1. 和 server 收到的一樣：一串 JPEG bytes
data = (ROOT / "data" / "esp32" / "esp32_purple.jpg").read_bytes()
print("收到", len(data), "bytes")

# 2. bytes → 照片（numpy 陣列）
arr = np.frombuffer(data, dtype=np.uint8)
image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
h, w, c = image.shape
print("照片：", w, "x", h, "，", c, "個顏色（B、G、R），每格", image.dtype)
print("左上角那一點 BGR =", image[0, 0])

# 3. 跟影片裡的一張比
sec, jpg = next(cam.read_video(VIDEO, every=90))
frame = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
print("ESP32：", look.stats(image))
print("影片 ：", look.stats(frame))

# 4. 直方圖：亮度 0～255 各有幾個像素，分成 4 段看
for name, im in (("ESP32", image), ("影片 ", frame)):
    hst = look.hist(im)
    parts = [int(hst[i:i + 64].sum() * 100 / hst.sum()) for i in range(0, 256, 64)]
    print(name, "暗 → 亮：", parts, "%")
