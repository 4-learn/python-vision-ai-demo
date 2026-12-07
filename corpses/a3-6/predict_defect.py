"""Action 3-6：用瑕疵模型看考試那份照片：框在哪、什麼瑕疵；再和 3-3（傳統）、3-5（CNN）比一比。

執行（在 repo 根目錄）：
    python corpses/a3-6/predict_defect.py                     # 老師練好的 models/defect-best.pt
    python corpses/a3-6/predict_defect.py models/defect-my.pt # 自己練的
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2

from tools import dataset, detect
from tools.paths import DEFECT_MODEL, ROOT

path = DEFECT_MODEL
if len(sys.argv) > 1:
    path = ROOT / sys.argv[1]
model = detect.load_model(path)
dataset.download()

# 1. 一張有污漬的：框在哪
image = cv2.imread(str(ROOT / "data" / "defect" / "stain.jpg"))
r = model.predict(image, imgsz=320, conf=0.25, verbose=False)[0]
print("stain.jpg 找到", len(r.boxes), "個框：", detect.find_defects(model, image))
cv2.imwrite(str(ROOT / "story" / "my" / "corpse_yolo_stain.jpg"), r.plot())

# 2. 考試那份：OK 25 張、NG 前 25 張（和 fake_defect_cam.py 送的一樣）
ok, ng = dataset.ok_ng("test")
right = 0
for paths, answer in ((ok[:25], True), (ng[:25], False)):
    for p in paths:
        has = len(detect.find_defects(model, cv2.imread(str(p)))) > 0
        if has == answer:
            right = right + 1
print("OK／NG 判斷：50 張對了", right, "張，準確率", round(right / 50, 2))
