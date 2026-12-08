"""Action 3-2：修色要不要開？三種設定各跑一次，比找到幾張「沒戴安全帽的頭」。

同一段影片（54 張），先用 --light 模擬某一種燈，再試：
    none（不調整）、gray_world（灰色世界）、gain（config.py 的 COLOR_GAIN）
比「正確顏色」時找到的張數：最接近的那一個＝建議。都沒有比 none 好 → 建議維持 none。

    python corpses/a3-2/tune_color.py --light purple
    python corpses/a3-2/tune_color.py --light yellow
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/、config.py

import argparse

import cv2
import numpy as np

import config
from tools import cam, detect, look
from tools.paths import MODEL, VIDEO

ap = argparse.ArgumentParser()
ap.add_argument("--light", default="purple", choices=sorted(look.LIGHTS))
a = ap.parse_args()

model = detect.load_model(MODEL)
frames = [cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR) for sec, jpg in cam.read_video(VIDEO, every=6)]
shots = [look.light(f, a.light) for f in frames]               # 在這種燈下拍到的


def count(images):
    n = 0
    for im in images:
        if detect.find_heads(model, im) > 0:
            n = n + 1
    return n


truth = count(frames)
print("燈：", a.light, "；正確顏色時找到", truth, "張（目標）")
result = {}
for mode in ("none", "gray_world", "gain"):
    result[mode] = count([look.fix(s, mode, config.COLOR_GAIN) for s in shots])
    note = "（COLOR_GAIN = " + str(config.COLOR_GAIN) + "）" if mode == "gain" else ""
    print("  ", mode.ljust(10), "找到", str(result[mode]).rjust(2), "張", note)

best = "gray_world"
for mode in ("gray_world", "gain"):
    if abs(result[mode] - truth) < abs(result[best] - truth):     # 比較接近目標才換
        best = mode
if best == "none":
    print("建議：維持 COLOR_FIX = \"none\"（修了沒有比較好）")
else:
    print("建議：COLOR_FIX = \"" + best + "\"（" + str(result["none"]) + " → " + str(result[best]) + " 張）")
