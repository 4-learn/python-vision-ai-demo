"""Action 1-1（筆電鏡頭）：找到你的鏡頭。

執行（在 repo 根目錄）：
    python webcam/a1_1_find.py
Mac 第一次會跳出「允許終端機使用相機」：按允許，再跑一次。
"""
import cv2

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)   # 找不到鏡頭時不要印一大堆警告

found = 0
for index in range(0):                      # 試 0、1、2 號
    cap = cv2.VideoCapture(index)
    if cap.isOpened():
        ok, frame = cap.read()
        if ok:
            h, w = frame.shape[:2]
            print("鏡頭", index, "：打得開，", w, "x", h)
            found = found + 1
    cap.release()
print("找到", found, "個鏡頭")
