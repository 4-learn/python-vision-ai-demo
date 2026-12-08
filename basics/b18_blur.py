"""basics 18：模糊要多糊？用「清晰度」量出來

    cv2.GaussianBlur(一塊, (k, k), 0)            k 越大越糊（要是奇數）
    cv2.Laplacian(灰階, cv2.CV_64F).var()        清晰度：邊越多數字越大，糊掉就變很小
執行（在 repo 根目錄）：
    python basics/b18_blur.py
"""
import cv2
import numpy as np

cap = cv2.VideoCapture("data/video/fall.mp4")
cap.set(cv2.CAP_PROP_POS_FRAMES, 72)
ok, frame = cap.read()
face = frame[124:227, 269:372]                       # 4-6 算出來的臉的框（第 3 秒）


def sharpness(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 1)


tiles = [face]
print("原本      清晰度", sharpness(face))
for k in (5, 21, 51):
    b = cv2.GaussianBlur(face, (k, k), 0)
    tiles.append(b)
    print("模糊", str(k).rjust(2), "×", str(k).ljust(2), "清晰度", sharpness(b))
cv2.imwrite("story/my/basics_blur.jpg", np.hstack(tiles))
print("並排存在 story/my/basics_blur.jpg（左到右：原本、5、21、51）")
