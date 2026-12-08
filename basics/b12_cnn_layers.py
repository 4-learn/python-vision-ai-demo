"""basics 12：一張照片走過 CNN，每一層變成什麼樣子？

用 3-5 會用到的 MobileNet（別人在 ImageNet 140 萬張照片上練好的）：
  1. 每一層出來的大小：照片越來越小、張數（channel）越來越多
  2. 第一層 16 個 kernel 對零件照片的反應，排成一張圖存起來
  3. 整個模型猜這張照片是什麼（ImageNet 1000 類）
執行（在 repo 根目錄；第一次會下載模型 10 MB）：
    python basics/b12_cnn_layers.py
"""
import cv2
import numpy as np
import torch
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights

weights = MobileNet_V3_Small_Weights.DEFAULT
model = mobilenet_v3_small(weights=weights).eval()

img = cv2.cvtColor(cv2.imread("data/defect/stain.jpg"), cv2.COLOR_BGR2RGB)
x = cv2.resize(img, (224, 224)) / 255.0
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
x = torch.tensor(x.transpose(2, 0, 1)[None], dtype=torch.float32)     # (1 張, 3 顏色, 224, 224)

# 1. 一層一層走
print("1. 進去：", tuple(x.shape[1:]), "（顏色 3、高 224、寬 224）")
out = x
with torch.no_grad():
    for i, layer in enumerate(model.features):
        out = layer(out)
        if i in (0, 1, 3, 6, 9, 12):
            print("   第", str(i).rjust(2), "層出來：", tuple(out.shape[1:]))
print("   → 越往後：照片越小（看越大的範圍）、張數越多（認得越多種花紋）")

# 2. 第一層 16 個 kernel 各自的反應
with torch.no_grad():
    first = model.features[0][0](x)[0].numpy()                         # (16, 112, 112)
tiles = []
for k in range(16):
    m = first[k]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6) * 255
    tiles.append(cv2.resize(m.astype(np.uint8), (112, 112)))
grid = np.vstack([np.hstack(tiles[r * 4:(r + 1) * 4]) for r in range(4)])
cv2.imwrite("story/my/basics_first_layer.jpg", grid)
print("2. 第一層 16 張反應圖：story/my/basics_first_layer.jpg（每一張＝一個 kernel 在找的東西）")

# 3. 猜這張是什麼
with torch.no_grad():
    prob = model(x).softmax(dim=1)[0]
top = prob.topk(3)
names = weights.meta["categories"]
print("3. ImageNet 猜：", [(names[i], round(p.item(), 2)) for p, i in zip(top.values, top.indices)])
print("   它沒看過「零件瑕疵」這一類 → 3-5 只換最後一層，教它分 OK／NG")
