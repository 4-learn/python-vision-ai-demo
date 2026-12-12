"""basics 11：PyTorch 最小訓練：學 y = 2x + 1（和 sklearn 的 fit 做一樣的事，只是每一步自己寫）

    torch.tensor(…)                    PyTorch 的陣列（和 NumPy 很像）
    nn.Linear(1, 1)                    一層：y = w·x + b（w、b 一開始是亂數）
    loss_fn = nn.MSELoss()             算「猜的」和「答案」差多少
    optimizer = torch.optim.Adam(…)    負責改 w、b
    訓練一步：zero_grad → 算 loss → backward（算該往哪改）→ step（改）
執行（在 repo 根目錄）：
    python basics/b11_torch.py
"""
import torch
import torch.nn as nn

torch.manual_seed(0)

# 1. 資料：x = 0～9，y = 2x + 1
x = torch.arange(10, dtype=torch.float32).reshape(-1, 1)     # shape (10, 1)：10 筆、每筆 1 個數字
y = 2 * x + 1
print("1. x 的 shape：", tuple(x.shape), "；前三筆 y：", y[:3].flatten().tolist())

# 2. 模型：一層 y = w·x + b
# Linear 是最簡單的一種模型（也叫一「層」）
model = nn.Linear(1, 1)
print("2. 一開始 w =", round(model.weight.item(), 2), "、b =", round(model.bias.item(), 2), "（亂數）")

# 3. 訓練
# nn.MSELoss(): 打分數的工具：量「猜的」和「答案」差多遠，越小越準
loss_fn = nn.MSELoss()
# 負責改 w、b 的工具：每一步照 loss 往對的方向改一點點（lr＝一次改多大步）
optimizer = torch.optim.Adam(model.parameters(), lr=0.1)
for step in range(1, 301):
    optimizer.zero_grad()          # 清掉上一步的方向
    loss = loss_fn(model(x), y)    # 猜、算差多少
    loss.backward()                # 算出 w、b 該往哪個方向改
    optimizer.step()               # 改一點點
    if step in (1, 10, 100, 300):
        print("3. 第", step, "步：loss =", round(loss.item(), 3), "；w =", round(model.weight.item(), 2), "、b =", round(model.bias.item(), 2))

# 4. 用：with torch.no_grad() 表示「只是要答案，不訓練」
with torch.no_grad():
    print("4. x = 20 →", round(model(torch.tensor([[20.0]])).item(), 1), "（答案 41）")
