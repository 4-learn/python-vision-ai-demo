"""Action 3-4：3-3 的模糊、找邊，其實都是「拿一個小格子（kernel）在照片上滑」＝卷積。

1. 自己用兩層 for 算一次卷積，和 cv2.filter2D 對答案
2. 換三個 kernel：模糊、橫的邊、直的邊，看 stain.jpg 哪裡亮
3. CNN 的第一層也是一堆 kernel：只是數字是學出來的
執行（在 repo 根目錄）：
    python corpses/a3-4/kernels.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools.paths import ROOT

# 1. 小照片 5×5，中間有一條直線
small = np.array([[0, 0, 9, 0, 0],
                  [0, 0, 9, 0, 0],
                  [0, 0, 9, 0, 0],
                  [0, 0, 9, 0, 0],
                  [0, 0, 9, 0, 0]], dtype=np.float32)
vertical = np.array([[-1, 0, 1],
                     [-1, 0, 1],
                     [-1, 0, 1]], dtype=np.float32)       # 左右差很多 → 數字大


def conv(image, kernel):
    """自己做卷積：kernel 在照片上一格一格滑，乘起來加總。"""
    h, w = image.shape
    out = np.zeros((h - 2, w - 2), dtype=np.float32)
    for y in range(h - 2):
        for x in range(w - 2):
            patch = image[x:x + 3, y:y + 3]
            out[y, x] = (patch * kernel).sum()
    return out


mine = conv(small, vertical)
opencv = cv2.filter2D(small, -1, vertical)[1:-1, 1:-1]     # OpenCV 做一樣的事（去掉外圈）
print("自己算的中間那一列：", mine[1])
print("cv2.filter2D     ：", opencv[1])
print("一樣嗎？", np.allclose(mine, opencv))

# 2. 三個 kernel 用在真的照片上
gray = cv2.cvtColor(cv2.imread(str(ROOT / "data" / "defect" / "stain.jpg")), cv2.COLOR_BGR2GRAY).astype(np.float32)
kernels = {
    "模糊": np.ones((3, 3), np.float32) / 9,
    "橫的邊": vertical.T,
    "直的邊": vertical,
}
for name, k in kernels.items():
    out = np.abs(cv2.filter2D(gray, -1, k))
    print(name, "：結果平均", round(float(out.mean()), 1), "，最大", round(float(out.max()), 1))
    cv2.imwrite(str(ROOT / "story" / "my" / ("kernel_" + name + ".jpg")), out.clip(0, 255).astype(np.uint8))

# 3. CNN 第一層：16 個 3×3 kernel（學出來的）
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
model = mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.DEFAULT)
first = model.features[0][0].weight.detach().numpy()        # 形狀：(16, 3, 3, 3)
print("CNN 第一層：", first.shape[0], "個 kernel，每個", first.shape[2], "×", first.shape[3], "，", first.shape[1], "個顏色")
print("第 1 個 kernel（紅色那層）：")
print(first[0, 0].round(2))
