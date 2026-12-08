"""Action 4-7：用平台收到的「疑似倒下」事件，練照護判斷器（和綜合 Workshop 2 的 step4_fit 一樣的做法）。

標答案：room-a（fall.mp4）第 5 秒以後是真的倒在地上（1）；room-b（shoelace.mp4）彎腰綁鞋帶全部是誤報（0）。
特徵：wide（框的寬 ÷ 高）、duration（躺了幾秒）。
執行（在 repo 根目錄；平台收過 fake_care_cam 的事件之後）：
    python corpses/a4-7-extra/3/fit_care_judge.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))
sys.path.append(str(Path(__file__).resolve().parents[3] / "platform"))

import joblib
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sqlalchemy import create_engine

from platform_db import CARE_JUDGE, DB

engine = create_engine("sqlite:///" + str(DB))
df = pd.read_sql("SELECT camera, sec, wide, duration FROM events WHERE kind = 'fall'", engine)
print("平台有", len(df), "筆疑似倒下")
if len(df) == 0:
    print("沒有事件可以學：先開平台、server、care_worker，跑 fake_care_cam.py")
    raise SystemExit(1)

df["label"] = 0
df.loc[(df["camera"] == "room-a") & (df["sec"] >= 5), "label"] = 1
print("真的倒下", int(df["label"].sum()), "筆，誤報", int(len(df) - df["label"].sum()), "筆")

X = df[["wide", "duration"]]
y = df["label"]
model = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)
print(export_text(model, feature_names=["wide", "duration"]))
print("訓練資料上答對", round(model.score(X, y), 2))

joblib.dump({"model": model, "high": 0.7, "low": 0.3}, CARE_JUDGE)
print("存好", CARE_JUDGE.name, "：平台下一筆就會用它")
