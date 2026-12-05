"""Action 2-6：把 helmet-best.pt 換成 ONNX 格式（一行）。

執行（在 repo 根目錄）：
    python corpses/a2-6/export_onnx.py
會產生 models/helmet-best.onnx
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

from ultralytics import YOLO

from tools.paths import MODEL

model = YOLO(str(MODEL))
path = model.export(format="onnx", imgsz=320)      # 用多大的照片匯出：之後推論也要一樣大
print("存好：", path)
