"""Action 4-4：ESP32 一秒 2 張，偶爾幾張沒拍到人（被擋住、Wi-Fi 掉包）→ id 會斷嗎？

two.mp4 一秒取 2 張，第 4～5.5 秒那 4 張故意換成全黑。
track_buffer：一個人不見了，要等幾張才把他忘掉（太小 → 回來時被當成新的人）。
執行（在 repo 根目錄）：
    python corpses/a4-4/track_gap.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import numpy as np
import yaml

from tools import pose
from tools.paths import ROOT

BUFFER = 1       # 不見了，等 10 張才忘掉（ESP32 一秒 2 張 → 5 秒）


def make_tracker(buffer):
    """複製 ultralytics 的 bytetrack.yaml，只改 track_buffer。"""
    import ultralytics
    cfg = yaml.safe_load(open(Path(ultralytics.__file__).parent / "cfg" / "trackers" / "bytetrack.yaml"))
    cfg["track_buffer"] = buffer
    path = ROOT / "story" / "my" / ("bytetrack_" + str(buffer) + ".yaml")
    path.parent.mkdir(parents=True, exist_ok=True)
    yaml.safe_dump(cfg, open(path, "w"))
    return path


tracker = make_tracker(BUFFER)
model = pose.load()
seen = set()
for sec, image in pose.frames(ROOT / "data" / "video" / "two.mp4", every=12):
    if 4.0 <= sec <= 5.5:
        image = np.zeros_like(image)                         # 這幾張沒拍到人
    found = pose.track(model, image, tracker=tracker)
    ids = sorted(p["id"] for p in found if p["id"] is not None)
    seen.update(ids)
    print(str(sec).rjust(4), "秒", ids if ids else "（沒人）")
print("track_buffer =", BUFFER, "：出現過的 id", sorted(seen), "共", len(seen), "個人")
