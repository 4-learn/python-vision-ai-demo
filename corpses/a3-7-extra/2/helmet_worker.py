"""Action 3-7：安全帽線的 worker（和 2-5 一樣，只是改拿 photos.helmet）。

執行（在 repo 根目錄）：
    python corpses/a3-7-extra/2/helmet_worker.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import config
from tools import alert, detect, mq, photo, track
from tools.paths import MODEL

model = detect.load_model(MODEL)
timer = track.Timer()


def handle(item, ack):
    image = photo.decode(mq.unpack(item))
    conf = detect.find_heads(model, image)
    if conf > 0:
        duration = timer.update(item["camera"], item["sec"])
        event = alert.make_event(item["camera"], item["sec"], conf, duration)
        status = alert.send(config.PLATFORM, event)
        print(item["camera"], item["sec"], "秒，沒戴安全帽，持續", duration, "秒 →", status, flush=True)
    ack()


mq.consume_line(handle, "defect")
