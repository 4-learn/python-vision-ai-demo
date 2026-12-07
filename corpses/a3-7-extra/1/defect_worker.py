"""Action 3-7：瑕疵線的 worker：拿 photos.defect 的照片 → 瑕疵模型 → 有瑕疵就送舊平台。

執行（在 repo 根目錄）：
    python corpses/a3-7-extra/1/defect_worker.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import config
from tools import alert, detect, mq, photo
from tools.paths import DEFECT_MODEL

model = detect.load_model(DEFECT_MODEL)


def handle(item, ack):
    image = photo.decode(mq.unpack(item))
    found = detect.find_defects(model, image)          # [(種類, 信心值), …]，大的在前
    if found:
        kind, conf = found[0]
        event = alert.make_defect_event(item["camera"], item["sec"], kind, conf)
        status = alert.send(config.PLATFORM, event)
        print(item["camera"], item["sec"], "秒，瑕疵", kind, conf, "→", status, flush=True)
        ack()


mq.consume_line(handle, "defect")
