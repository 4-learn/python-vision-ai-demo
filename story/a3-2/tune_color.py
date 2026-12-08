"""Action 3-2：修色要不要開？三種設定各跑一次，比找到幾張「沒戴安全帽的頭」。

同一段影片（54 張），先用 --light 模擬某一種燈，再試：
    none（不調整）、gray_world（灰色世界）、gain（config.py 的 COLOR_GAIN）
比「正確顏色」時找到的張數：最接近的那一個＝建議。都沒有比 none 好 → 建議維持 none。

    python story/a3-2/tune_color.py --light purple
    python story/a3-2/tune_color.py --light yellow
    python story/a3-2/tune_color.py --video data/video/helmet_purple.mp4   # 上課示範：「ESP32 錄下來的」偏紫影片
    python story/a3-2/tune_color.py --video story/my/cam-01.mp4            # 自己 ESP32 錄的（1-4 record_video.py）

用自己的影片時，沒有「正確顏色」可以比：改比「找到幾張」，比 none 多才建議開。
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
ap.add_argument("--video", default=None, help="自己 ESP32 錄的影片（1-4 record_video.py 做的）")
a = ap.parse_args()

model = detect.load_model(MODEL)
if a.video:                                                     # 自己 ESP32 錄的：本來就是那種燈
    shots = [cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR) for sec, jpg in cam.read_video(a.video, every=1)]
    frames = None
else:                                                           # 老師的影片：用 --light 模擬
    frames = [cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR) for sec, jpg in cam.read_video(VIDEO, every=6)]
    shots = [look.light(f, a.light) for f in frames]           # 在這種燈下拍到的


def count(images):
    n = 0
    for im in images:
        if detect.find_heads(model, im) > 0:
            n = n + 1
    return n


if frames is not None:
    truth = count(frames)
    print("燈：", a.light, "；正確顏色時找到", truth, "張（目標）")
else:
    truth = len(shots)                                          # 沒有正確答案：越多越好
    print("影片：", a.video, "；共", len(shots), "張（沒有正確顏色可比：找到越多越好）")
result = {}
for mode in ("none", "gray_world", "gain"):
    result[mode] = count([look.fix(s, mode, config.COLOR_GAIN) for s in shots])
    note = "（COLOR_GAIN = " + str(config.COLOR_GAIN) + "）" if mode == "gain" else ""
    print("  ", mode.ljust(10), "找到", str(result[mode]).rjust(2), "張", note)

best = "none"
for mode in ("gray_world", "gain"):
    if abs(result[mode] - truth) < abs(result[best] - truth):     # 比較接近目標才換
        best = mode
if best == "none":
    print("建議：維持 COLOR_FIX = \"none\"（修了沒有比較好）")
else:
    print("建議：COLOR_FIX = \"" + best + "\"（" + str(result["none"]) + " → " + str(result[best]) + " 張）")
