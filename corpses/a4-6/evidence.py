"""Action 4-6：報警要附證據照，但不能拍到長輩的臉 → 先把臉模糊再存。

存「倒下前 1 秒」和「報警那一刻」兩張，臉都糊掉；檢查：模糊後的臉看不出細節。
執行（在 repo 根目錄）：
    python corpses/a4-6/evidence.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools import pose
from tools.paths import ROOT


def blur_faces(image, people):
    out = image.copy()
    for p in people:
        box = pose.face_box(p["kp"], image.shape)
        if box is None:
            continue
        x1, y1, x2, y2 = box
        face = out[y1:y2, x1:x2]
        out[y1:y2, x1:x2] = cv2.GaussianBlur(face, (51, 51), 0)     # 糊到看不出是誰
    return out


def sharpness(image, box):
    """框裡的清晰度（越小越糊）：拉普拉斯的變異數。"""
    x1, y1, x2, y2 = box
    gray = cv2.cvtColor(image[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    return round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 1)


model = pose.load()
keep = {3.0: "before", 8.5: "alarm"}            # 4-5 在 8.5 秒報警；倒下前選 3 秒
folder = ROOT / "story" / "my" / "corpse_evidence"
folder.mkdir(parents=True, exist_ok=True)
for sec, image in pose.frames(ROOT / "data" / "video" / "fall.mp4", every=12):
    if sec not in keep:
        continue
    people = pose.people(model, image)
    safe = blur_faces(image, people)
    box = pose.face_box(people[0]["kp"], image.shape)
    print(sec, "秒 臉的框", box, "清晰度：原本", sharpness(image, box), "→ 模糊後", sharpness(safe, box))
    path = folder / (keep[sec] + ".jpg")
    cv2.imwrite(str(path), image)
    saved = cv2.imread(str(path))                              # 讀回來檢查：存進去的真的糊了嗎？
    print("   存好", path.name, "：檔案裡的臉清晰度", sharpness(saved, box), "（JPEG 會多一點雜訊：< 30 算糊掉）")
