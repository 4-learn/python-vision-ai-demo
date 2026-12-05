"""Action 2-6：.pt 和 .onnx 考同一段影片：每張多快、答案差多少。

執行（在 repo 根目錄，先跑過 export_onnx.py）：
    python story/a2-6/compare.py
"""
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

from tools import cam, detect, photo
from tools.paths import MODEL, VIDEO

ONNX = MODEL.with_suffix(".onnx")

images = []
for sec, jpg in cam.read_video(VIDEO, every=3):
    images.append(photo.decode(jpg))

answers = {}
for path in [MODEL, ONNX]:
    model = detect.load_model(path)
    detect.find_heads(model, images[0])             # 暖機：第一張比較慢，不算
    start = time.time()
    confs = []
    for image in images:
        confs.append(detect.find_heads(model, image))
    ms = (time.time() - start) / len(images) * 1000
    heads = 0
    for c in confs:
        if c > 0:
            heads = heads + 1
    answers[path.suffix] = confs
    print(path.name, "：每張", round(ms), "毫秒，", heads, "張有 head")

diff = 0
for i in range(len(images)):
    d = abs(answers[".pt"][i] - answers[".onnx"][i])
    if d > diff:
        diff = d
print("同一張照片，信心值最多差", round(diff, 2))
