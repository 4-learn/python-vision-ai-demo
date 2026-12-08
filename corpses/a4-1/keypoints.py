"""Action 4-1：躺著和彎腰，框看起來差不多 → 換 YOLO-pose：每個人 17 個點。

同一支 fall.mp4：第 2 秒走路、第 6 秒倒在地上。看框、看點有什麼不一樣。
執行（在 repo 根目錄）：
    python corpses/a4-1/keypoints.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2

from tools import pose
from tools.paths import ROOT

model = pose.load()
video = ROOT / "data" / "video" / "fall.mp4"

for sec, image in pose.frames(video, every=12):
    if sec not in (2.0, 6.0):
        continue
    found = pose.people(model, image)
    print("== 第", sec, "秒：", len(found), "個人")
    for p in found:
        kp = p["kp"]
        print("框", p["box"], "信心值", p["conf"])
        for i in (0, 5, 6, 11, 12, 15, 16):                    # 鼻子、肩、髖、腳踝
            print("  ", i, pose.KP[i], kp[i])
        ankle_y = (kp[15][1] + kp[16][1]) / 2
        print("  頭比腳高", round(kp[0][1] - ankle_y), "像素（照片的 y 往下越大）")
    out = image.copy()
    for p in found:
        for x, y in p["kp"]:
            cv2.circle(out, (x, y), 4, (0, 0, 255), -1)
    cv2.imwrite(str(ROOT / "story" / "my" / ("corpse_pose_" + str(sec) + ".jpg")), out)
