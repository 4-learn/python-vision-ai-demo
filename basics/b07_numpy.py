"""basics 07：NumPy 陣列：照片就是一個 3 維陣列

    np.array(…)          做一個陣列
    a.shape              形狀（高, 寬, 顏色）
    a.dtype              每一格的型別（照片是 uint8：0～255）
    a[y, x]              一個點：先列（y）再行（x）
    a[y1:y2, x1:x2]      切一塊
    a.mean()             平均
執行（在 repo 根目錄）：
    python basics/b07_numpy.py
"""
import numpy as np

# 1. 一張 3×4 的灰階小照片
gray = np.array([[0, 50, 100, 150],
                 [10, 60, 110, 160],
                 [20, 70, 120, 255]], dtype=np.uint8)
print("1. shape：", gray.shape, "（3 列 × 4 行）")
print("   dtype：", gray.dtype, "（0～255）")
print("   第 2 列、第 4 行（y=1, x=3）：", gray[1, 3])
print("   左上 2×2 那一塊：\n", gray[0:2, 0:2])
print("   平均亮度：", gray.mean())

# 2. 彩色照片多一維：每個點 3 個數字（B, G, R）
color = np.zeros((2, 3, 3), dtype=np.uint8)     # 全黑
color[0, 0] = [255, 0, 0]                       # 左上：藍（OpenCV 是 B、G、R 的順序）
color[1, 2] = [0, 0, 255]                       # 右下：紅
print("2. 彩色 shape：", color.shape, "（高 2、寬 3、3 個顏色）")
print("   左上：", color[0, 0], "右下：", color[1, 2])
print("   每個顏色的平均（B, G, R）：", color.reshape(-1, 3).mean(axis=0).round(1))

# 3. 整個陣列一次算（不用 for）
print("3. 每格 +100：\n", gray.astype(int) + 100)
print("   比 100 暗的位置：\n", gray < 100)

# 4. uint8 會「繞回去」：255 + 1 = 0
print("4. uint8 的 250 + 10 =", np.array([250], dtype=np.uint8) + np.uint8(10), "← 超過 255 會繞回來，要先轉 float")
