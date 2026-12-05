"""綜合 Workshop 2 的 step4_fit.py：從平台資料庫讀事件、標答案、fit 判斷器、存 judge.joblib。

執行（在 repo 根目錄，平台要先收過 fake_cam 的事件）：
    python platform/fit_judge.py
跑完記得重開平台以外的事都不用做：平台每收一筆都會重新讀 judge.joblib。
"""
import joblib
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sqlalchemy import create_engine

from platform_db import DB, JUDGE

engine = create_engine("sqlite:///" + str(DB))
df = pd.read_sql("SELECT sec, conf, duration FROM events", engine)
print("資料庫裡有", len(df), "筆事件")
if len(df) == 0:
    print("沒有事件可以學：先開平台和 server（port 在 config.py），跑一次 fake_cam.py")
    raise SystemExit(1)

# 標答案：第 2～5 秒那段是真的沒戴（1），其他是誤報（0）
df["label"] = 0
df.loc[(df["sec"] >= 2) & (df["sec"] <= 5), "label"] = 1
print("該叫", int(df["label"].sum()), "筆，不該叫", int(len(df) - df["label"].sum()), "筆")

X = df[["conf", "duration"]]
y = df["label"]
model = DecisionTreeClassifier(max_depth=1, random_state=0).fit(X, y)
print(export_text(model, feature_names=["conf", "duration"]))

joblib.dump({"model": model, "high": 0.7, "low": 0.3}, JUDGE)
print("存好", JUDGE.name, "：HIGH 0.7、LOW 0.3")
