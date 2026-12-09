"""Action 1-4：把 server 收到的 ESP32 照片，照時間順序串成一段影片（之後當自己的測試素材）。

server（story/a1-4）每收一張就存在 story/my/photos/攝影機名稱/時間.jpg。
這支把某一台的照片接起來，存成 story/my/攝影機名稱.mp4。

    python story/a1-4/record_video.py cam-01
    python story/a1-4/record_video.py cam-01 2       # 一秒幾張（ESP32 大約 2～3，預設 2）

錄好的影片可以給 fake_cam.py、3-2 的 tune_color.py 用（--video 那個檔）。
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import cv2

from tools.paths import PHOTOS, ROOT

camera = sys.argv[1] if len(sys.argv) > 1 else "cam-01"
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0

files = sorted((PHOTOS / camera).glob("*.jpg"))              # 檔名是時間：排序＝照時間
if not files:
    print("沒有照片：", PHOTOS / camera)
    print("先開 story/a1-4 的 server，讓 ESP32 送一陣子照片")
    raise SystemExit(1)

first = cv2.imread(str(files[0]))
h, w = first.shape[:2]
out = ROOT / "story" / "my" / (camera + ".mp4")
# 先試 avc1（H.264：VS Code、QuickTime、瀏覽器都播得出來）；這台不支援就退回 mp4v
writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"avc1"), fps, (w, h))
codec = "avc1"
if not writer.isOpened():
    writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    codec = "mp4v"
count = 0
for f in files:
    img = cv2.imread(str(f))
    if img is None:                                          # 壞掉的照片：跳過
        continue
    if img.shape[:2] != (h, w):                              # 中途改過解析度：縮成一樣大
        img = cv2.resize(img, (w, h))
    writer.write(img)
    count = count + 1
writer.release()
print("串好：", out.relative_to(ROOT), "；", count, "張，", w, "x", h, "，一秒", fps, "張，共", round(count / fps, 1), "秒（" + codec + "）")
if codec == "mp4v":
    print("提醒：這台的 OpenCV 不支援 avc1，存成 mp4v。VS Code／QuickTime 可能播不出來（綠色或黑色），")
    print("      但 OpenCV 讀得到：fake_cam.py、tune_color.py 照樣能用")
