"""Action 5-1：很多 worker 同時寫平台 → SQLite 會不會漏？換 PostgreSQL 只改一行 DB_URL。

開 32 個 thread，每個送 50 筆事件到平台（一共 1600 筆），送完數平台收到幾筆、失敗幾筆。
執行（在 repo 根目錄；平台要先開）：
    python corpses/a5-1/many_writers.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))   # 找得到 tools/、config.py

import threading
import time

import requests

import config
from tools import alert

WRITERS = 32
EACH = 50
fail = []


def writer(n):
    for i in range(EACH):
        event = alert.make_event("w" + str(n), i, 0.9, 1.0)
        try:
            alert.send(config.PLATFORM, event)
        except Exception as e:
            fail.append(type(e).__name__)


info = requests.get(config.PLATFORM + "/db").json()
print("平台用的資料庫：", info["db"])
before = requests.get(config.PLATFORM + "/summary").json()["events"]
t0 = time.time()
threads = [threading.Thread(target=writer, args=(n,)) for n in range(WRITERS)]
for t in threads:
    t.start()
for t in threads:
    t.join()
after = requests.get(config.PLATFORM + "/summary").json()["events"]
print(WRITERS, "個 worker × 每個", EACH, "筆 =", WRITERS * EACH, "筆，花了", round(time.time() - t0, 1), "秒")
print("平台多了", after - before, "筆；失敗", len(fail), "筆", sorted(set(fail)))
