"""Action 1-1（沒有攝影機）：看影片的資訊。

執行（在 repo 根目錄）：
    python video/a1_1_info.py
"""
import cv2

VIDEO = "data/video/helmet.mp4"

cap = cv2.VideoCapture(VIDEO)
if not cap.isOpened():
    print("打不開：", VIDEO)
else:
    fps = cap.get(cv2.CAP_PROP_FPS)
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("一秒", round(fps), "格，共", count, "格，", round(count / fps, 1), "秒，", w, "x", h)
cap.release()
