"""Action 3-3：客戶新需求：零件表面有沒有瑕疵？傳統做法 v1（不用 AI）。

步驟：灰階 → 模糊（去掉車刀紋）→ 二值化（暗的地方變白）→ 只看零件裡面 → 輪廓 → 數面積夠大的。
執行（在 repo 根目錄）：
    python corpses/a3-3/defect_v1.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools.paths import ROOT

THRESHOLD = 120     # 比這個暗的算「可能是瑕疵」（正常表面大約 130～200）
MIN_AREA = 200      # 比這個小的輪廓不算（車刀紋、雜點）


def find_defects(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7, 7), 0)                                   # 1. 模糊
    _, dark = cv2.threshold(blur, THRESHOLD, 255, cv2.THRESH_BINARY)       # 2. 暗的變白
    _, part = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)                  # 3. 零件在哪（背景是黑的）
    part = cv2.erode(part, np.ones((25, 25), np.uint8))                        #    往內縮，邊緣不算
    dark = cv2.bitwise_and(dark, part)
    contours, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)   # 4. 輪廓
    big = []
    for c in contours:
        if cv2.contourArea(c) >= MIN_AREA:                                     # 5. 面積夠大才算
            big.append(c)
    return big


for name in ("stain.jpg", "ok.jpg"):
    image = cv2.imread(str(ROOT / "data" / "defect" / name))
    defects = find_defects(image)
    areas = [int(cv2.contourArea(c)) for c in defects]
    verdict = "NG" if defects else "OK"
    print(name, "→", verdict, "：", len(defects), "個瑕疵，面積", areas)

    # 畫出來存檔：story/my/corpse_defect_<name>
    out = image.copy()
    cv2.drawContours(out, defects, -1, (0, 0, 255), 2)
    (ROOT / "story" / "my").mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(ROOT / "story" / "my" / ("corpse_defect_" + name)), out)

# 換一盞燈：同一張照片亮一點、暗一點
image = cv2.imread(str(ROOT / "data" / "defect" / "ok.jpg"))
for bright in (1.0, 0.8, 0.6):
    im = (image.astype(np.float32) * bright).clip(0, 255).astype(np.uint8)
    print("ok.jpg 亮度 ×", bright, "→", len(find_defects(im)), "個瑕疵")
