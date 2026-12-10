"""basics 09：3-3 用到的五個 OpenCV 工具，各跑一次（用一張自己畫的照片，看得出差別）

    cv2.GaussianBlur(img, (7, 7), 0)                     模糊
    cv2.threshold(gray, 門檻, 255, cv2.THRESH_BINARY_INV) 二值化：比門檻暗的變白（255），其他變黑（0）
    cv2.findContours(黑白圖, …)                           找白色區塊的輪廓
    cv2.contourArea(輪廓)                                 輪廓的面積（幾個像素）
    cv2.drawContours(img, 輪廓們, -1, 顏色, 粗細)          畫出來
執行（在 repo 根目錄）：
    python basics/b09_opencv_tools.py
"""
import cv2
import numpy as np

# 1. 畫一張 200×200 的灰色照片：一個大黑點、一個小黑點、一些雜點
img = np.full((200, 200), 180, dtype=np.uint8)   # 200×200、每格都是 180（淺灰）＝正常表面
cv2.circle(img, (60, 60), 25, 40, -1)           # 大黑點（半徑 25）
cv2.circle(img, (150, 140), 6, 60, -1)          # 小黑點（半徑 6）
rng = np.random.default_rng(0)
for i in range(300):                            # 雜點
    img[rng.integers(0, 200), rng.integers(0, 200)] = 30

# 2. 模糊：雜點被抹平
blur = cv2.GaussianBlur(img, (7, 7), 0)
print("1. 最暗的點：模糊前", img.min(), "→ 模糊後", blur.min())

# 3. 二值化：比 120 暗的變白
_, mask = cv2.threshold(blur, 120, 255, cv2.THRESH_BINARY_INV)
print("2. 二值化後只剩兩種值：", np.unique(mask), "；白色像素", int((mask == 255).sum()), "個")

# 4. 找輪廓、量面積
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
areas = [int(cv2.contourArea(c)) for c in contours]
print("3. 找到", len(contours), "個輪廓，面積：", sorted(areas, reverse=True))
big = [c for c in contours if cv2.contourArea(c) >= 200]
print("4. 面積 ≥ 200 的：", len(big), "個（小黑點、雜點都不算）")

# 5. 畫出來
out = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
cv2.drawContours(out, big, -1, (0, 0, 255), 2)
cv2.imwrite("story/my/basics_contours.jpg", np.hstack([cv2.cvtColor(blur, cv2.COLOR_GRAY2BGR),
                                                       cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR), out]))
print("5. 存好 story/my/basics_contours.jpg（左：模糊、中：二值化、右：輪廓）")
