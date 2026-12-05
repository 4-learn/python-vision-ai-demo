"""Action 2-5：worker：從 RabbitMQ 拿照片 → YOLO → 持續秒數 → 送舊平台。

執行（在 repo 根目錄）：
    python corpses/a2-7-extra/2/worker.py 0          # 第 0 號 worker，拿 photos.0 的照片
    python corpses/a2-7-extra/2/worker.py 1          # 第 1 號 worker，拿 photos.1 的照片
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

from tools import photo, detect, track, alert, mq
from tools.paths import MODEL

MODEL = MODEL.with_suffix(".onnx")       # 2-6：改用 ONNX（先跑 export_onnx.py）
import config

WORKER = 0
if len(sys.argv) > 1:
    WORKER = int(sys.argv[1])

model = detect.load_model(MODEL)
timer = track.Timer()


def handle(item, ack):
    image = photo.decode(mq.unpack(item))
    conf = detect.find_heads(model, image)
    if conf > 0:
        duration = timer.update(item["camera"], item["sec"])
        event = alert.make_event(item["camera"], item["sec"], conf, duration)
        status = alert.send(config.PLATFORM, event)
        print(item["camera"], item["sec"], "秒，持續", duration, "秒 →", status, flush=True)
        ack()                                   # 做完了：RabbitMQ 可以刪掉這張


mq.consume(handle, worker=WORKER, prefetch=1)
