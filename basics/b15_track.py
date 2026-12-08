"""basics 15：predict 和 track 差在哪？track 多給每個人一個 id

    model.predict(照片)                   每一張各算各的，沒有 id
    model.track(照片, persist=True)       記得上一張的人：同一個人下一張還是同一個 id
    r.boxes.id                            每個人的 id（predict 時是 None）
執行（在 repo 根目錄）：
    python basics/b15_track.py
"""
import cv2
from ultralytics import YOLO

model = YOLO("models/yolo11n-pose.pt")
cap = cv2.VideoCapture("data/video/two.mp4")
frames = []
i = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    if i % 24 == 0:                       # 一秒 1 張
        frames.append(f)
    i = i + 1
print("取了", len(frames), "張（一秒 1 張）")

r = model.predict(frames[0], verbose=False)[0]
print("predict：boxes.id =", r.boxes.id, "← 沒有 id")

for n, f in enumerate(frames[:6]):
    r = model.track(f, persist=True, verbose=False)[0]
    ids = [int(x) for x in r.boxes.id]
    xs = [round(b[0]) for b in r.boxes.xyxy.tolist()]
    print("第", n, "秒 track：id", ids, "左邊 x", xs)
