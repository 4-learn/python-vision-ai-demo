"""basics 10：卷積的圖：kernel 在照片上滑一遍，會變成什麼？

一張真的零件照片（data/defect/stain.jpg），四個 3×3 kernel，各做一次卷積，
把結果排成一張圖存起來：story/my/basics_kernels.jpg
執行（在 repo 根目錄）：
    python basics/b10_conv_pictures.py
"""
import cv2
import numpy as np

gray = cv2.cvtColor(cv2.imread("data/defect/stain.jpg"), cv2.COLOR_BGR2GRAY)
gray = cv2.resize(gray, (256, 256)).astype(np.float32)

kernels = {
    "原圖（什麼都不做）": np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]], np.float32),
    "模糊（9 格平均）": np.ones((3, 3), np.float32) / 9,
    "直的邊（左右差）": np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], np.float32),
    "橫的邊（上下差）": np.array([[-1, -1, -1], [0, 0, 0], [1, 1, 1]], np.float32),
    "銳利（中間加重）": np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], np.float32),
}
tiles = []
for name, k in kernels.items():
    out = cv2.filter2D(gray, -1, k)
    if "邊" in name:
        out = np.abs(out) * 3                    # 邊的數字有正有負：取絕對值、放大看得清楚
    print(name.ljust(10), "→ 結果範圍", round(float(out.min())), "～", round(float(out.max())))
    tiles.append(np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite("story/my/basics_kernels.jpg", np.hstack(tiles))
print("存好 story/my/basics_kernels.jpg（由左到右：", "、".join(kernels), "）")

# 一個位置手算：kernel 蓋在 (y=100, x=100) 那 3×3 上
patch = gray[99:102, 99:102]
k = kernels["直的邊（左右差）"]
print("手算 (100, 100)：patch =", patch.astype(int).tolist())
print("   × kernel 再加總 =", float((patch * k).sum()), "；filter2D 算的 =", float(cv2.filter2D(gray, -1, k)[100, 100]))
