"""Action 3-2：偏紫的照片，YOLO 抓不到 head → 把顏色修回來。

同一段影片（54 張）：原本、變成 ESP32 的樣子、兩種修法，各偵測一次，比有 head 的張數。
執行（在 repo 根目錄）：
    python corpses/a3-2/fix_color.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools import cam, detect, look
from tools.paths import MODEL, VIDEO

model = detect.load_model(MODEL)
frames = []
for sec, jpg in cam.read_video(VIDEO, every=6):
    frames.append(cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR))


def count_heads(images):
    n = 0
    for im in images:
        if detect.find_heads(model, im) > 0:
            n = n + 1
    return n


purple = [look.esp32_look(f) for f in frames]

# 修法 1：灰色世界（不用準備，每張自己算）
fixed1 = [look.white_balance(p) for p in purple]

# 修法 2：校正（裝機時拍一次「顏色已知的東西」，算出三個倍數，之後每張都乘）
g = look.gain(purple[0], frames[0])          # 正確的顏色 ÷ 攝影機拍到的
fixed2 = [look.apply_gain(p, g) for p in purple]

print("校正倍數 B、G、R =", g.round(2))
print("顏色  原本：", look.stats(frames[0]))
print("顏色  ESP32：", look.stats(purple[0]))
print("顏色  校正：", look.stats(fixed2[0]))
print("原本        ：", count_heads(frames), "/", len(frames), "張有 head")
print("ESP32 的樣子 ：", count_heads(purple), "/", len(frames), "張有 head")
print("修法 1 灰色世界：", count_heads(fixed1), "/", len(frames), "張有 head")
print("修法 2 校正   ：", count_heads(fixed2), "/", len(frames), "張有 head")
