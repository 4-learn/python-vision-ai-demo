"""Action 5-3：一張壞掉的照片，會不會卡住整條 queue？

放 10 張進 photos.care：第 3 張是壞的（不是 JPEG）。worker 處理：
  壞的 → reject()：搬到 photos.dead，繼續做下一張
  好的 → ack()
最後看：做完幾張、photos.dead 有幾張、photos.care 還剩幾張。
執行（在 repo 根目錄；RabbitMQ 要開著）：
    python story/a5-3/dead_letter.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

import threading
import time

from tools import cam, mq, photo
from tools.paths import ROOT

mq.purge_lines(("care", "dead"))
jpgs = [jpg for sec, jpg in cam.read_video(ROOT / "data" / "video" / "fall.mp4", every=24)][:10]
jpgs[2] = b"this is not a jpeg"                       # 第 3 張壞掉
for i, jpg in enumerate(jpgs):
    mq.publish_line(mq.pack("room-a", i, jpg), "care")
print("放進 photos.care：", len(jpgs), "張（第 3 張是壞的）")

done = []


def handle(item, ack, reject):
    image = photo.decode(mq.unpack(item))
    if image is None:                                 # 壞照片：放棄，不要卡住
        print("編號", item["sec"], "那張壞了（第", int(item["sec"]) + 1, "張）→ photos.dead")
        reject()
        return
    done.append(item["sec"])
    ack()


threading.Thread(target=mq.consume_line, args=(handle, "care"), daemon=True).start()
time.sleep(8)
print("做完", len(done), "張：", done)
print("photos.dead 有", mq.count_line("dead"), "張；photos.care 還剩", mq.count_line("care"), "張")
