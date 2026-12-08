"""basics 02：OpenCV 讀影片（讀鏡頭也一樣，只是 0 換成影片路徑）

    cap = cv2.VideoCapture(路徑或 0)   打開
    ok, frame = cap.read()             讀下一格：ok 是 True／False，frame 是照片
    cap.get(cv2.CAP_PROP_FPS)          一秒幾格
執行（在 repo 根目錄）：
    python basics/b02_opencv_video.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import cv2

from tools.paths import ROOT, VIDEO

cap = cv2.VideoCapture(str(VIDEO))           # 鏡頭：cv2.VideoCapture(0)
print("打開了嗎？", cap.isOpened())
print("一秒幾格：", cap.get(cv2.CAP_PROP_FPS))
print("一共幾格：", int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
print("寬 × 高：", int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), "×", int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))

count = 0
while True:
    ok, frame = cap.read()                   # 一次讀一格
    if not ok:                               # 讀完了（鏡頭：拔掉了）
        break
    count = count + 1
    if count == 30:
        out = ROOT / "story" / "my" / "basics_frame30.jpg"
        out.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(out), frame)         # 存成 JPEG
        print("第 30 格存成", out.name, "，大小", frame.shape)
cap.release()
print("讀了", count, "格")
