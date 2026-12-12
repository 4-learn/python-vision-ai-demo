"""Action 3-5：讓模型自己學 kernel：CNN 遷移學習，判斷零件 OK 還是 NG。

借一個別人在 ImageNet 練好的 CNN（MobileNet），前面的 kernel 不動，只重練最後一層。
OK、NG 各取一樣多張（不然模型全猜 NG 也有 85% 準：train 裡 NG 1012／1195 張）。CPU 約 1 分鐘。
執行（在 repo 根目錄）：
    python story/a3-5/cnn_okng.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import random

import cv2
import numpy as np
import torch
import torch.nn as nn
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights

from tools import dataset
from tools.paths import ROOT

random.seed(0)
torch.manual_seed(0)
dataset.download()

SIZE = 160
MEAN = np.array([0.485, 0.456, 0.406])     # ImageNet 照片的平均顏色（練這個模型時用的）
STD = np.array([0.229, 0.224, 0.225])


def load(split):
    ok, ng = dataset.ok_ng(split)
    ng = random.sample(ng, len(ok))                 # OK、NG 一樣多
    xs = []
    ys = []
    for path, y in [(p, 0) for p in ok] + [(p, 1) for p in ng]:
        im = cv2.imread(str(path))
        im = cv2.cvtColor(cv2.resize(im, (SIZE, SIZE)), cv2.COLOR_BGR2RGB) / 255.0
        im = (im - MEAN) / STD                      # 和練這個模型時一樣：減平均、除標準差
        xs.append(im.transpose(2, 0, 1))            # (高, 寬, 顏色) → (顏色, 高, 寬)
        ys.append(y)
    return torch.tensor(np.array(xs), dtype=torch.float32), torch.tensor(ys)


x_train, y_train = load("train")
x_test, y_test = load("test")
print("訓練", len(x_train), "張、考試", len(x_test), "張（OK、NG 各半）")

# 1. 借別人練好的 CNN
model = mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.DEFAULT)
for p in model.parameters():
    p.requires_grad = False

# 2. 最後一層換成 2 類：OK、NG（只有這層會學）
model.classifier[3] = nn.Linear(model.classifier[3].in_features, 2)
optimizer = torch.optim.Adam(model.classifier.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()

for epoch in range(1, 9):
    model.train()
    # 把 366 張照片的編號洗牌。
    order = torch.randperm(len(x_train))
    for i in range(0, len(x_train), 32):
        idx = order[i:i + 32]
        # 清掉上一批算出來的方向
        optimizer.zero_grad()
        # 猜，再算差多少
        loss = loss_fn(model(x_train[idx]), y_train[idx])
        # 想：最後一層的數字該往哪邊改，loss 才會變小。
        loss.backward()
        # 改：照剛剛算出的方向，把最後一層的數字改一點點。
        optimizer.step()
    # 切換成「考試模式」
    model.eval()
    # 只考試、不學習
    with torch.no_grad():
        # 考 50 張，算答對幾成。由裡往外看
        acc = (model(x_test).argmax(dim=1) == y_test).float().mean().item()
    print("第", epoch, "輪：考試準確率", round(acc, 2))

(ROOT / "models").mkdir(exist_ok=True)
torch.save(model.state_dict(), ROOT / "models" / "okng_cnn.pt")
print("存好：models/okng_cnn.pt")
