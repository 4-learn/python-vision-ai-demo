"""Action 1-2（沒有攝影機）：拿出第 3 秒那一格，存成 JPEG。

執行（在 repo 根目錄）：
    python video/a1_2_photo.py
"""
import cv2

VIDEO = "data/video/helmet.mp4"
SEC = 3

cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_FRAMES, int(SEC * fps * 10))     # 跳到第 SEC 秒
ok, frame = cap.read()
cap.release()
if not ok:
    print("拿不到第", SEC, "秒")
else:
    h, w = frame.shape[:2]
    cv2.imwrite("story/my/video.jpg", frame)
    size = len(open("story/my/video.jpg", "rb").read()) // 1024
    print("第", SEC, "秒：", w, "x", h, "，", size, "KB → story/my/video.jpg")
