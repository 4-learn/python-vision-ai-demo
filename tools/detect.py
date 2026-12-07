"""黑盒子：YOLO 偵測。

    load_model(path)           載入模型（server 啟動時載一次就好）
    find_heads(model, image)   照片裡 head（類別 1＝沒戴安全帽）的最高信心值；沒有就 0
    busy()                     這一刻有幾張照片在等或正在偵測（Action 2 用來看 server 有沒有被卡住）
    find_defects(model, image) 瑕疵模型（Action 3）：[(種類, 信心值), …]，信心值大的在前

一個模型一次只偵測一張（和真的 GPU 一樣），其他張要排隊。
"""
import threading

from ultralytics import YOLO

import config

_busy = 0
_count_lock = threading.Lock()
_model_lock = threading.Lock()      # 同一時間只讓一張用模型


def busy():
    return _busy


def load_model(path):
    print("[detect] 載入模型", path)
    return YOLO(str(path), task="detect")     # .onnx 也看得懂


def find_heads(model, image):
    global _busy
    with _count_lock:
        _busy = _busy + 1
    try:
        with _model_lock:
            r = model.predict(image, conf=0.25, imgsz=640, verbose=False)[0]
    finally:
        with _count_lock:
            _busy = _busy - 1
    best = 0.0
    classes = r.boxes.cls.tolist()
    scores = r.boxes.conf.tolist()
    for i in range(len(classes)):
        if int(classes[i]) == 1 and scores[i] > best:
            best = round(scores[i], 2)
    if getattr(config, "SHOW_DETECT", False):
        names = [model.names[int(c)] for c in classes]
        if best > 0:
            print("[detect] head", best, "（這張找到", len(classes), "個框：", names, "）", flush=True)
        else:
            print("[detect] 沒有 head（這張找到", len(classes), "個框：", names, "）", flush=True)
    return best


def find_defects(model, image, conf=0.25):
    with _model_lock:
        r = model.predict(image, conf=conf, imgsz=320, verbose=False)[0]
    found = []
    for c, s in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist()):
        found.append((model.names[int(c)], round(s, 2)))
    found.sort(key=lambda x: -x[1])
    return found
