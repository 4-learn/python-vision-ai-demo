"""黑盒子：server 收到照片之後用的工具。

    decode(data)          JPEG bytes → 照片（numpy 陣列）；壞掉的回傳 None
                          Action 3-2 起：照 config.COLOR_FIX 修色（預設 "none"＝不動）
    save(camera, data)    存到 story/my/photos/哪一台/，回傳檔案路徑
    cameras()             photos/ 底下有哪幾台
    stats(camera)         這台收到幾張、平均幾 KB、一秒幾張
"""
import time
from pathlib import Path

import cv2
import numpy as np

from tools.paths import PHOTOS, ROOT


def decode(data):
    arr = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        return None
    import config
    from tools import look
    return look.fix(image, getattr(config, "COLOR_FIX", "none"), getattr(config, "COLOR_GAIN", (1.0, 1.0, 1.0)))


def save(camera, data):
    folder = PHOTOS / (camera or "unknown")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (time.strftime("%H%M%S") + f"_{time.time() % 1:.3f}"[1:].replace(".", "") + ".jpg")
    path.write_bytes(data)
    return str(path.relative_to(ROOT))


def cameras():
    if not PHOTOS.exists():
        return []
    return sorted(p.name for p in PHOTOS.iterdir() if p.is_dir())


def stats(camera):
    files = sorted((PHOTOS / camera).glob("*.jpg"), key=lambda p: p.stat().st_mtime)
    if not files:
        return {"count": 0, "avg_kb": 0, "fps": 0}
    kb = sum(f.stat().st_size for f in files) / len(files) / 1024
    span = files[-1].stat().st_mtime - files[0].stat().st_mtime
    fps = (len(files) - 1) / span if span > 0 else 0
    return {"count": len(files), "avg_kb": round(kb, 1), "fps": round(fps, 1)}
