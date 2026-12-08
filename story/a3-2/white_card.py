"""Action 3-2：算校正倍數。攝影機前面放一張白紙，拍一張，丟給這支程式。

    python story/a3-2/white_card.py 白紙照片.jpg
    python story/a3-2/white_card.py --demo purple      # 沒有照片：用程式做一張「在偏紫的燈下拍到的白紙」

印出 COLOR_GAIN，貼進 config.py（還要把 COLOR_FIX 改成 "gain"，先用 tune_color.py 試過再改）。
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2
import numpy as np

from tools import look

if len(sys.argv) > 2 and sys.argv[1] == "--demo":
    paper = np.full((200, 300, 3), 200, np.uint8)            # 一張正確的白紙（B＝G＝R）
    shot = look.light(paper, sys.argv[2])
    print("示範：在「" + sys.argv[2] + "」的燈下拍白紙")
elif len(sys.argv) > 1:
    shot = cv2.imread(sys.argv[1])
    if shot is None:
        print("讀不到照片：", sys.argv[1]); raise SystemExit(1)
else:
    print(__doc__); raise SystemExit(1)

h, w = shot.shape[:2]
middle = shot[h // 4: h * 3 // 4, w // 4: w * 3 // 4]         # 只看中間：白紙在正中間
b, g, r = middle.reshape(-1, 3).mean(axis=0)
target = (b + g + r) / 3                                    # 白紙應該 B＝G＝R：拉到三個的平均
gain = (round(float(target / b), 2), round(float(target / g), 2), round(float(target / r), 2))
print("白紙拍到的 B、G、R：", round(b), round(g), round(r))
print("COLOR_GAIN =", gain)
