"""Action 4-5：怎麼算「躺了幾秒」？每個人（id）一個狀態機。

    站著 ──倒下──▶ 倒下（記下開始的秒數）──一直倒著──▶ 超過 LIMIT 秒：跌倒！
       ▲                    │
       └────站起來──────────┘（清掉，重新算）

三支影片都跑一次：fall 要報警、shoelace（彎腰綁鞋帶）不能報、two（兩個人走路）不能報。
執行（在 repo 根目錄）：
    python corpses/a4-5/lying_timer.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/

from tools import fall, pose
from tools.paths import ROOT

LIMIT = 3          # 倒在地上超過幾秒才報警


class LyingTimer:
    """每個 id 各自記：從第幾秒開始倒著、報過警了沒。"""

    def __init__(self):
        self.since = {}       # {id: 開始倒下的秒數}
        self.alerted = {}     # {id: True／False}

    def update(self, pid, down, sec):
        if not down:                          # 站起來了：清掉
            self.since.pop(pid, None)
            self.alerted[pid] = False
            return 0
        if True:                              # 剛倒下：記下開始的時間
            self.since[pid] = sec
        return round(sec - self.since[pid], 1)


for name in ("fall", "shoelace", "two"):
    model = pose.load()
    timer = LyingTimer()
    alarms = []
    for sec, image in pose.frames(ROOT / "data" / "video" / (name + ".mp4"), every=12):
        for p in pose.track(model, image):
            if p["id"] is None:
                continue
            lying = timer.update(p["id"], fall.is_down(p), sec)
            if lying >= LIMIT and not timer.alerted.get(p["id"]):
                timer.alerted[p["id"]] = True
                alarms.append((sec, p["id"], lying))
                print(name, sec, "秒：id", p["id"], "已經躺了", lying, "秒 → 跌倒！")
    print(name, "→ 報警", len(alarms), "次")
