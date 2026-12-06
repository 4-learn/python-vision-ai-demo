"""Action 1-3（沒有攝影機）：每 3 格取 1 格（和 Homework、fake_cam 一樣）。

執行（在 repo 根目錄）：
    python video/a1_3_every.py
"""
import cv2

VIDEO = "data/video/helmet.mp4"
EVERY = 3

cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
i = 0
kept = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    if i % EVERY == 0:
        kept = kept + 1
        i = i + 1
cap.release()
print("讀了", i, "格，每", EVERY, "格取 1 格：留下", kept, "張")
print("等於一秒", round(fps / EVERY), "張")
