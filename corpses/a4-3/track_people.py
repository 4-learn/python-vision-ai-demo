"""Action 4-3：綁鞋帶也像倒下 → 要看「倒了多久」→ 要知道「是同一個人」。

two.mp4：兩位長輩一起走、交錯。每一張給每個人一個 id，下一張同一個人還是同一個 id。
執行（在 repo 根目錄）：
    python corpses/a4-3/track_people.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

from tools import pose
from tools.paths import ROOT

model = pose.load()
last = {}          # {id: 上一張的 x}
jumps = 0          # 同一個 id 一下子跳很遠：多半是換成另一個人了
for sec, image in pose.frames(ROOT / "data" / "video" / "two.mp4", every=12):    # 一秒 2 張，像 ESP32
    found = pose.track(model, image, persist=False)          # persist=True：記得上一張的人
    row = []
    for p in sorted(found, key=lambda p: p["box"][0]):      # 從左到右
        pid = p["id"]
        x = p["box"][0]
        if pid in last and abs(x - last[pid]) > 80:
            jumps = jumps + 1
            row.append("id " + str(pid) + " 在 x=" + str(x) + " ←跳了")
        else:
            row.append("id " + str(pid) + " 在 x=" + str(x))
        last[pid] = x
    print(str(sec).rjust(4), "秒", " | ".join(row))
print("出現過的 id：", sorted(last), "；同一個 id 跳很遠", jumps, "次")
