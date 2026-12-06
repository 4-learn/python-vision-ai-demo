"""教師驗收用：沒有鏡頭的電腦，把 helmet.mp4 假裝成「鏡頭 0」，跑 webcam/ 底下的程式。

    python tests/fake_webcam.py webcam/a1_1_find.py
影片會一直重播，速度照 30 fps，和真的鏡頭一樣。
"""
import runpy
import sys
import time
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
VIDEO = str(ROOT / "data" / "video" / "helmet.mp4")
_real = cv2.VideoCapture


class FakeCam:
    """像真的鏡頭：時間一直走。read() 給的是「現在這一刻」那一格，不是下一格。"""

    def __init__(self, index, *args):
        self.cap = _real(VIDEO) if index == 0 else _real("沒有這個鏡頭.mp4")
        self.start = time.time()
        self.frames = []
        if self.cap.isOpened():
            while True:
                ok, frame = self.cap.read()
                if not ok:
                    break
                self.frames.append(frame)
        self.last = -1

    def isOpened(self):
        return len(self.frames) > 0

    def read(self):
        if not self.frames:
            return False, None
        i = int((time.time() - self.start) * 30)
        while i == self.last:                         # 和真的鏡頭一樣：一秒最多 30 格
            time.sleep(0.005)
            i = int((time.time() - self.start) * 30)
        self.last = i
        return True, self.frames[i % len(self.frames)]   # 影片放完就重播

    def release(self):
        self.cap.release()

    def get(self, prop):
        return self.cap.get(prop)


def fake(index, *args):
    if isinstance(index, int):
        return FakeCam(index)
    return _real(index, *args)


cv2.VideoCapture = fake
script = sys.argv[1]
sys.argv = sys.argv[1:]
sys.path.insert(0, str(ROOT))
runpy.run_path(script, run_name="__main__")
