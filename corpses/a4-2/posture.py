"""Action 4-2：有了 17 個點，怎麼判斷「倒下」？兩個數字：框的寬高比、軀幹角度。

三支影片：fall（走 → 跌倒 → 躺著）、shoelace（彎腰綁鞋帶）、two（兩個人走路）。
執行（在 repo 根目錄）：
    python corpses/a4-2/posture.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import math

from tools import pose
from tools.paths import ROOT

WIDE = 1.2      # 框的寬 ÷ 高 超過這個：橫的
TILT = 60       # 軀幹離垂直超過這個角度：倒了


def torso_angle(kp):
    """肩膀中點 → 髖中點，和「垂直往下」差幾度（0＝站直、90＝躺平）。"""
    sx = (kp[5][0] + kp[6][0]) / 2
    sy = (kp[5][1] + kp[6][1]) / 2
    hx = (kp[11][0] + kp[12][0]) / 2
    hy = (kp[11][1] + kp[12][1]) / 2
    return round(math.degrees(math.atan2(abs(hx - sx), abs(hy - sy) + 0.001)))


def is_down(p):
    x1, y1, x2, y2 = p["box"]
    wide = (x2 - x1) / (y2 - y1)
    return wide > WIDE or torso_angle(p["kp"]) > TILT


model = pose.load()
for name in ("fall", "shoelace", "two"):
    print("==", name)
    for sec, image in pose.frames(ROOT / "data" / "video" / (name + ".mp4"), every=24):
        row = []
        for p in pose.people(model, image):
            x1, y1, x2, y2 = p["box"]
            mark = "倒下" if is_down(p) else "  "
            row.append("寬高 " + str(round((x2 - x1) / (y2 - y1), 1)) + " 角度 " + str(torso_angle(p["kp"])) + " " + mark)
        print(str(sec).rjust(4), "秒", " | ".join(row))
