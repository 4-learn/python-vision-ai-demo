"""Homework 的練習資料：假裝值班的人，把平台上的事件一筆一筆按「確認／誤報」。

規則（老師看過影片定的）：第 2～5 秒真的有人沒戴安全帽 → 確認；其他 → 誤報。
真的上線時這一步是人在看板上按的；這裡用 PATCH 做一樣的事。
執行（在 repo 根目錄；平台要先開、收過 fake_cam 的事件）：
    python corpses/homework/label_like_a_human.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import requests

import config

events = requests.get(config.PLATFORM + "/events").json()
n = {"confirmed": 0, "false_alarm": 0}
for e in events:
    if e["kind"] != "no_helmet" or e["label"]:
        continue
    label = "confirmed" if 2 <= e["sec"] <= 5 else "false_alarm"
    requests.patch(config.PLATFORM + "/events/" + str(e["id"]), json={"label": label})
    n[label] = n[label] + 1
print("按了：確認", n["confirmed"], "、誤報", n["false_alarm"])
