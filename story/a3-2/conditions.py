"""Action 3-2：一次只改一個條件，看 YOLO 還找不找得到 head（簡報「老師實測：偏紫，抓不到 head」那張表）。

同一支 helmet.mp4、每 3 格取 1 張（108 張，和 fake_cam.py 一樣），每一列只改一件事，
用安全帽模型數：幾張找得到 head、找到的平均信心值。
執行（在 repo 根目錄；CPU 約 1～2 分鐘）：
    python story/a3-2/conditions.py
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
for sec, jpg in cam.read_video(VIDEO, every=3):
    frames.append(cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR))


def darker(image, k):
    """變暗：每個像素乘 k（0.5＝暗一半）"""
    return (image.astype(np.float32) * k).clip(0, 255).astype(np.uint8)


def to_vga(image):
    """縮成 640×480 那麼大（長邊 640）"""
    h, w = image.shape[:2]
    s = 640 / max(h, w)
    return cv2.resize(image, (int(w * s), int(h * s)))


def bad_jpeg(image, quality=10):
    """用很爛的畫質重新壓一次 JPEG（10：一格一格的方塊）"""
    ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


conditions = [
    ("原始", lambda im: im),
    ("只變暗（× 0.5）", lambda im: darker(im, 0.5)),
    ("只變暗（× 0.3）", lambda im: darker(im, 0.3)),
    ("只縮成 VGA", to_vga),
    ("只 JPEG 品質很爛", bad_jpeg),
    ("只偏紫（綠 × 0.75）", lambda im: look.esp32_look(im)),
    ("變暗 0.3 → 加 CLAHE", lambda im: look.clahe(darker(im, 0.3))),
    ("偏紫 → 加白平衡", lambda im: look.white_balance(look.esp32_look(im))),
]

print("一次只改一個條件".ljust(18), "有 head".rjust(10), "  平均信心值")
for name, change in conditions:
    found = []
    for im in frames:
        conf = detect.find_heads(model, change(im))
        if conf > 0:
            found.append(conf)
    avg = round(sum(found) / len(found), 2) if found else 0
    print(name.ljust(18), (str(len(found)) + " / " + str(len(frames))).rjust(10), "  ", avg)
