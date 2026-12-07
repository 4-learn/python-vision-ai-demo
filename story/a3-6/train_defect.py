"""Action 3-6：CNN 只說 NG，不說瑕疵在哪 → 用 YOLO 練一個瑕疵模型，框出位置和種類。

用 CPU 練：照片縮成 320、只練幾輪（課堂上約 10～15 分鐘），練好的模型存成 models/defect-best.pt。
老師用 4-learn（4 核心）練 25 輪的版本放在 repo 裡，時間不夠就直接用它。
執行（在 repo 根目錄）：
    python story/a3-6/train_defect.py           # 練 5 輪（約 12 分鐘）
    python story/a3-6/train_defect.py 25        # 練 25 輪（約 1 小時）
"""
import shutil
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

from ultralytics import YOLO

from tools import dataset
from tools.paths import ROOT

EPOCHS = 5
if len(sys.argv) > 1:
    EPOCHS = int(sys.argv[1])

dataset.download()
model = YOLO("yolo11n.pt")                      # 從 COCO 練好的開始（遷移學習）
model.train(data=str(dataset.yaml_path()), imgsz=320, epochs=EPOCHS, batch=16,
            device="cpu", workers=2, plots=False,
            project=str(ROOT / "runs"), name="defect", exist_ok=True)

best = ROOT / "runs" / "defect" / "weights" / "best.pt"
shutil.copy(best, ROOT / "models" / "defect-my.pt")
print("練好了：models/defect-my.pt（老師的是 models/defect-best.pt）")
