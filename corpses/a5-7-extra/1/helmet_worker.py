"""Action 3-7：安全帽線的 worker（和 2-5 一樣，只是改拿 photos.helmet）。

執行（在 repo 根目錄）：
    python corpses/a5-7-extra/1/helmet_worker.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import config
from tools import alert, detect, mq, photo, track
from tools.paths import MODEL

model = detect.load_model(MODEL)
timer = track.Timer()


def handle(item, ack, reject):
    image = photo.decode(mq.unpack(item))
    if image is None:                         # 5-3：壞照片不要卡住 queue
        print(item["camera"], item["sec"], "秒：壞照片 → photos.dead", flush=True)
        reject()
        return
    conf = detect.find_heads(model, image)
    if conf > 0:
        duration = timer.update(item["camera"], item["sec"])
        event = alert.make_event(item["camera"], item["sec"], conf, duration)
        status = alert.send(config.PLATFORM, event)
        print(item["camera"], item["sec"], "秒，沒戴安全帽，持續", duration, "秒 →", status, flush=True)
    ack()


mq.consume_line(handle, "helmet")
