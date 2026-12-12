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

# 顏色順序 BGR → RGB
# OpenCV 讀進來是 B、G、R；這個 CNN 是用 R、G、B 的照片練的，要換成它熟悉的順序
img = cv2.cvtColor(cv2.imread("data/defect/stain.jpg"), cv2.COLOR_BGR2RGB)
# ① 縮成 224 × 224
# ② ÷ 255：每格從 0～255 變成 0～1（0→0.0、128→0.5、255→1.0），CNN 練的時候吃的就是 0～1
x = cv2.resize(img, (224, 224)) / 255.0
# normalize（標準化）：每個顏色調成「以 0 為中心」，大多落在 -2～2
# ① 減平均 [R, G, B] = ImageNet 一百多萬張照片的平均 → 比平均亮變正、暗變負
# ② 除標準差 [R, G, B] = ImageNet 照片的變化幅度
# 例：紅 0.78 → (0.78 − 0.485) ÷ 0.229 ≈ 1.29
# 這個 CNN 練的時候每張都這樣處理過，我們照做它才看得懂；兩串數字固定，照抄就好
# x = (x − ImageNet 的平均) ÷ ImageNet 的變化幅度
# 讓 CNN 看到它熟悉的數字範圍
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
# 數字不變，只換擺法：顏色搬到最前面（3 張 R、G、B 圖）、外面包成「1 張」、換成 PyTorch 格式
x = torch.tensor(x.transpose(2, 0, 1)[None], dtype=torch.float32)     # (1 張, 3 顏色, 224, 224)

# 1. 一層一層走
print("1. 進去：", tuple(x.shape[1:]), "（顏色 3、高 224、寬 224）")
out = x

# torch.no_grad：這一段程式全部「只看不學」
# model.features：MobileNet「看照片」的那 13 層（邊 → 紋路 → 形狀）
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
    # 把這張圖的數字拉到 0～255，才能存成看得見的灰階圖
    m = (m - m.min()) / (m.max() - m.min() + 1e-6) * 255
    # 縮放成 112 × 112（16 張一樣大才拼得起來），放進清單 tiles
    tiles.append(cv2.resize(m.astype(np.uint8), (112, 112)))

# 4 × 4 排成一張圖，每一張＝一個 kernel 在找的東西，存起來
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
