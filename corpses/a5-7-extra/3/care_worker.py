"""Action 4-7：照護線的 worker：拿 photos.care 的照片 → YOLO-pose ＋追蹤 → 每台攝影機、每個人算躺了幾秒 → 送舊平台。

只要軀幹 > 60 度就送「疑似倒下」：要不要叫人，交給平台的照護判斷器（4-7 練的）決定。
執行（在 repo 根目錄）：
    python corpses/a5-7-extra/3/care_worker.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import config
from tools import alert, fall, mq, photo, pose

TILT = 60
models = {}          # 每台攝影機一個 pose 模型：追蹤會記住「上一張」，不能混在一起
since = {}           # {(攝影機, id): 開始倒下的秒數}


def handle(item, ack, reject):
    camera = item["camera"]
    if camera not in models:
        models[camera] = pose.load()
    image = photo.decode(mq.unpack(item))
    if image is None:                         # 5-3：壞照片不要卡住 queue
        print(camera, item["sec"], "秒：壞照片 → photos.dead", flush=True)
        reject()
        return
    for p in pose.track(models[camera], image):
        if p["id"] is None:
            continue
        key = (camera, p["id"])
        if fall.torso_angle(p["kp"]) <= TILT:
            since.pop(key, None)                # 站起來了：重新算
            continue
        if key not in since:
            since[key] = item["sec"]
        duration = round(item["sec"] - since[key], 1)
        x1, y1, x2, y2 = p["box"]
        wide = round((x2 - x1) / (y2 - y1), 2)
        event = alert.make_fall_event(camera, item["sec"], p["id"], wide, duration)
        status = alert.send(config.PLATFORM, event)
        print(camera, item["sec"], "秒 id", p["id"], "寬高", wide, "躺了", duration, "秒 →", status, flush=True)
    ack()


mq.consume_line(handle, "care")
