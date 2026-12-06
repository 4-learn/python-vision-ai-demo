"""Action 1-3（筆電鏡頭）：一直拍 5 秒，每 0.5 秒取一張，算一秒幾張。

執行（在 repo 根目錄）：
    python webcam/a1_3_rate.py
"""
import time

import cv2

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)   # 找不到鏡頭時不要印一大堆警告

INDEX = 0
EVERY = 0.5                                 # 每幾秒取一張

cap = cv2.VideoCapture(INDEX)
start = time.time()
last = -EVERY
frames = 0
kept = 0
while time.time() - start < 5:
    ok, frame = cap.read()
    if not ok:
        break
    frames = frames + 1
    now = time.time() - start
    if now - last >= EVERY:
        last = now
        kept = kept + 1
cap.release()
print("5 秒讀了", frames, "格（鏡頭一秒約", frames // 5, "格）")
print("每", EVERY, "秒取一張：留下", kept, "張")
