"""Action 3-2（老師用）：做上課示範用的「ESP32 偏紫影片」data/video/helmet_purple.mp4。

helmet.mp4 每 6 格取 1 張（一秒 5 張，和 ESP32 差不多），每張用 look.esp32_look 把綠色乘 0.75，
存成一支固定的 mp4。之後每次示範都用這一支：結果每次都一樣。
學生用自己的 ESP32 錄：python story/a1-4/record_video.py cam-01 → story/my/cam-01.mp4，流程一樣。

    python story/a3-2/make_purple_video.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools import cam, look
from tools.paths import ROOT, VIDEO

out = ROOT / "data" / "video" / "helmet_purple.mp4"
writer = None
count = 0
for sec, jpg in cam.read_video(VIDEO, every=6):
    image = look.esp32_look(cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR))
    if writer is None:
        h, w = image.shape[:2]
        writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"avc1"), 5, (w, h))   # 播得出來的格式
        if not writer.isOpened():
            writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), 5, (w, h))
    writer.write(image)
    count = count + 1
writer.release()
print("存好：", out.relative_to(ROOT), "；", count, "張，一秒 5 張")
