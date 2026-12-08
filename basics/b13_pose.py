"""basics 13：YOLO-pose：和學過的 YOLO 一樣 predict，只是每個人多了 17 個點

    r = model.predict(照片)[0]
    r.boxes.xyxy          每個人的框（和偵測一樣）
    r.keypoints.xy        每個人 17 個點的 (x, y)：形狀 (人數, 17, 2)
    r.keypoints.conf      每個點的信心值：形狀 (人數, 17)；被擋住的點信心值低
執行（在 repo 根目錄）：
    python basics/b13_pose.py
"""
import cv2
from ultralytics import YOLO

NAMES = ["鼻子", "左眼", "右眼", "左耳", "右耳", "左肩", "右肩", "左手肘", "右手肘", "左手腕", "右手腕",
         "左髖", "右髖", "左膝", "右膝", "左腳踝", "右腳踝"]

model = YOLO("models/yolo11n-pose.pt")
cap = cv2.VideoCapture("data/video/fall.mp4")
cap.set(cv2.CAP_PROP_POS_FRAMES, 48)            # 第 2 秒（一秒 24 格）
ok, frame = cap.read()

r = model.predict(frame, verbose=False)[0]
print("找到", len(r.boxes), "個人")
print("keypoints.xy 的形狀：", tuple(r.keypoints.xy.shape), "（人數, 17 個點, x 和 y）")
xy = r.keypoints.xy[0].tolist()
conf = r.keypoints.conf[0].tolist()
for i in range(17):
    print(str(i).rjust(2), NAMES[i].ljust(4), "x =", round(xy[i][0]), " y =", round(xy[i][1]), " 信心值", round(conf[i], 2))

out = frame.copy()
for i, (x, y) in enumerate(xy):
    cv2.circle(out, (int(x), int(y)), 4, (0, 0, 255), -1)
    cv2.putText(out, str(i), (int(x) + 5, int(y) - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
cv2.imwrite("story/my/basics_pose.jpg", out)
print("點和編號畫在 story/my/basics_pose.jpg")
