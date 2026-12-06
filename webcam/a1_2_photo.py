"""Action 1-2（筆電鏡頭）：拍一張，存成 JPEG。

執行（在 repo 根目錄）：
    python webcam/a1_2_photo.py
"""
import cv2

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)   # 找不到鏡頭時不要印一大堆警告

INDEX = 0                                   # 1-1 找到的號碼

cap = cv2.VideoCapture(INDEX)
ok, frame = cap.read()
cap.release()
if not ok:
    print("拍不到：鏡頭", INDEX, "打不開")
else:
    h, w = frame.shape[:2]
    cv2.imwrite("story/my/webcam.jpg", frame)
    size = len(open("story/my/webcam.jpg", "rb").read()) // 1024
    print("拍好了：", w, "x", h, "，", size, "KB → story/my/webcam.jpg")
