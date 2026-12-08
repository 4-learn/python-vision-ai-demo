"""Action 5-5：值班的人看不到事件 → 看板（platform/dashboard.html）＋「確認／誤報」按鈕。

這支程式做三件事，和人在瀏覽器上操作一樣：
  1. 送 3 筆事件進平台
  2. 讀這一格的 dashboard.html，看 JavaScript 按鈕會送出哪些 label
  3. 照看板按鈕的做法：PATCH /events/{id}，一筆確認、一筆誤報，再讀回來
執行（在 repo 根目錄；平台要先開）：
    python corpses/a5-5/check_dashboard.py
    瀏覽器打開 http://localhost:8001/ 看看板
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import re

import requests

import config
from tools import alert

P = config.PLATFORM

ids = []
for sec, conf, dur in ((2.1, 0.9, 1.5), (3.0, 0.85, 0.2), (5.5, 0.6, 2.0)):
    alert.send(P, alert.make_event("cam-01", sec, conf, dur))
events = requests.get(P + "/events").json()
ids = [e["id"] for e in events][-3:]
print("平台有", len(events), "筆事件，最後三筆 id：", ids)

html = (Path(__file__).parent / "dashboard.html").read_text(encoding="utf-8")   # 這一格自己的看板（改好再複製到 platform/）
print("看板：呼叫 /events", "fetch(\"/events\")" in html, "；按鈕送 PATCH", "method: \"PATCH\"" in html)
script = re.search(r"<script>(.*)</script>", html, re.S).group(1)
print("按鈕送出的 label：", sorted(set(re.findall(r'button\("[^"]+", e\.id, "([a-z_-]+)"\)', script))))

labels = sorted(set(re.findall(r'button\("[^"]+", e\.id, "([a-z_-]+)"\)', script)))
for event_id, label in zip(ids, labels):
    r = requests.patch(P + "/events/" + str(event_id), json={"label": label})
    print("PATCH", event_id, label, "→", r.status_code, r.json())
bad = requests.patch(P + "/events/" + str(ids[2]), json={"label": "maybe"})
print("PATCH", ids[2], "maybe →", bad.status_code, "（平台只收 confirmed、false_alarm）")
after = {e["id"]: e["label"] for e in requests.get(P + "/events").json()}
print("讀回來：", {i: after[i] for i in ids})
