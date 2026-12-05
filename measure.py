"""Action 1-5：photos/ 裡收到多少、多大、多快。

執行（在 repo 根目錄）：
    python measure.py
"""
from tools import photo

for camera in photo.cameras():
    s = photo.stats(camera)
    print(camera,
          s["count"], "張",
          s["avg_kb"], "KB",
          s["fps"], "張/秒")
