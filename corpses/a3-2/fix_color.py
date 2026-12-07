"""Action 3-2：偏紫的照片，YOLO 抓不到 head → 白平衡修回來。

同一段影片（108 張）：原本、變成 ESP32 的樣子、修過，各偵測一次，比有 head 的張數。
執行（在 repo 根目錄）：
    python corpses/a3-2/fix_color.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/
sys.path.append(str(Path(__file__).resolve().parent))      # 找得到 look_buggy.py

import cv2
import numpy as np

from tools import cam, detect
import look_buggy as look
from tools.paths import MODEL, VIDEO

model = detect.load_model(MODEL)
frames = []
for sec, jpg in cam.read_video(VIDEO, every=3):
    frames.append(cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR))


def count_heads(images):
    n = 0
    for im in images:
        if detect.find_heads(model, im) > 0:
            n = n + 1
    return n


purple = [look.esp32_look(f) for f in frames]
fixed = [look.white_balance(p) for p in purple]

print("一張的顏色（原本）：", look.stats(frames[0]))
print("一張的顏色（ESP32）：", look.stats(purple[0]))
print("一張的顏色（修過）：", look.stats(fixed[0]))
print("原本       ：", count_heads(frames), "/", len(frames), "張有 head")
print("ESP32 的樣子：", count_heads(purple), "/", len(frames), "張有 head")
print("白平衡修過 ：", count_heads(fixed), "/", len(frames), "張有 head")
