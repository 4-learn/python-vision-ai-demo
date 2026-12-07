"""repo 裡常用的路徑：在 repo 的哪一層執行都找得到。"""
import os
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "1")      # 不上網檢查更新

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "data" / "video" / "helmet.mp4"   # 綜合 Workshop 2 那段影片
MODEL = ROOT / "models" / "helmet-best.pt"       # 綜合 Workshop 1 老師練的真實模型
PHOTOS = ROOT / "story" / "my" / "photos"        # server 收到的照片
PLATFORM_DIR = ROOT / "story" / "my" / "platform"   # 舊平台的資料庫、判斷器
DEFECT_MODEL = ROOT / "models" / "defect-best.pt"  # Action 3-6 練的瑕疵模型
