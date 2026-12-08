"""黑盒子：人的姿勢（Action 4，照護機構）。

    load()                       載入 YOLO-pose（17 個點）
    frames(video, every)         讀影片，每 every 格給你 (第幾秒, 照片)
    people(model, image)         照片裡每個人：[{"box": (x1,y1,x2,y2), "conf": 0.9, "kp": 17 個 (x, y)}, …]
    track(model, image, tracker) 和 people 一樣，但每個人多一個 "id"（同一個人下一張還是同一個 id）
    face_box(kp, shape)          用鼻子、眼睛、耳朵圍出臉的框（Action 4-6 模糊用）
    KP                           17 個點的名字：0 鼻子、5／6 左右肩、11／12 左右髖、15／16 左右腳踝…
"""
import cv2

from ultralytics import YOLO

from tools.paths import ROOT

POSE_MODEL = ROOT / "models" / "yolo11n-pose.pt"
KP = ["鼻子", "左眼", "右眼", "左耳", "右耳", "左肩", "右肩", "左手肘", "右手肘", "左手腕", "右手腕",
      "左髖", "右髖", "左膝", "右膝", "左腳踝", "右腳踝"]


def load():
    print("[pose] 載入模型", POSE_MODEL.name)
    return YOLO(str(POSE_MODEL))


def frames(video, every=12):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    i = 0
    while True:
        ok, image = cap.read()
        if not ok:
            break
        if i % every == 0:
            yield round(i / fps, 1), image
        i = i + 1
    cap.release()


def _unpack(r):
    out = []
    ids = r.boxes.id.tolist() if r.boxes.id is not None else [None] * len(r.boxes)
    for pid, box, conf, kp in zip(ids, r.boxes.xyxy.tolist(), r.boxes.conf.tolist(), r.keypoints.xy.tolist()):
        out.append({"id": None if pid is None else int(pid), "box": tuple(round(v) for v in box),
                    "conf": round(conf, 2), "kp": [(round(x), round(y)) for x, y in kp]})
    return out


def people(model, image):
    return _unpack(model.predict(image, imgsz=640, verbose=False)[0])


def track(model, image, tracker="bytetrack.yaml", persist=True):
    return _unpack(model.track(image, imgsz=640, verbose=False, persist=persist, tracker=str(tracker))[0])


def face_box(kp, image_shape, pad=1.6):
    """用鼻子、眼睛、耳朵 5 個點圍出臉的框（再放大一點）；點都是 0 就回 None。"""
    pts = [kp[i] for i in range(5) if kp[i][0] > 0 and kp[i][1] > 0]
    if not pts:
        return None
    xs = [x for x, y in pts]
    ys = [y for x, y in pts]
    cx = (min(xs) + max(xs)) / 2
    cy = (min(ys) + max(ys)) / 2
    size = max(max(xs) - min(xs), max(ys) - min(ys), 20) * pad
    h, w = image_shape[:2]
    x1 = max(0, int(cx - size))
    y1 = max(0, int(cy - size))
    x2 = min(w, int(cx + size))
    y2 = min(h, int(cy + size))
    return x1, y1, x2, y2
