"""黑盒子：YOLO 偵測。

    load_model(path)           載入模型（server 啟動時載一次就好）
    find_heads(model, image)   照片裡 head（類別 1＝沒戴安全帽）的最高信心值；沒有就 0
"""
from ultralytics import YOLO


def load_model(path):
    print("[detect] 載入模型", path)
    return YOLO(str(path), task="detect")     # .onnx 也看得懂


def find_heads(model, image):
    r = model.predict(image, conf=0.25, imgsz=640, verbose=False)[0]
    best = 0.0
    classes = r.boxes.cls.tolist()
    scores = r.boxes.conf.tolist()
    for i in range(len(classes)):
        if int(classes[i]) == 1 and scores[i] > best:
            best = round(scores[i], 2)
    return best
