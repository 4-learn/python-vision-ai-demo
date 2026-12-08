"""Homework：值班的人在看板按的「確認／誤報」，拿回來重練判斷器，比新舊。

步驟：
  1. 從平台讀「有人按過」的事件（label 不是空的）
  2. confirmed → 1（該叫）、false_alarm → 0（不該叫）
  3. 用一半練新的判斷器，另一半當考卷；舊的判斷器也考同一份
  4. 新的比較好，才換上去（存成 judge.joblib，舊的留一份 judge_old.joblib）
執行（在 repo 根目錄；平台要先收過事件、看板按過）：
    python corpses/homework/retrain.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))
sys.path.append(str(Path(__file__).resolve().parents[2] / "platform"))

import shutil

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sqlalchemy import create_engine

from platform_db import DB_URL, JUDGE

engine = create_engine(DB_URL)
df = pd.read_sql("SELECT sec, conf, duration, alert_status, label FROM events "
                 "WHERE kind = 'no_helmet' AND label IN ('confirmed', 'false_alarm')", engine)
print("值班的人按過", len(df), "筆：確認", int((df["label"] == "confirmed").sum()),
      "、誤報", int((df["label"] == "false_alarm").sum()))
if len(df) < 10:
    print("太少了：先讓看板多按幾筆")
    raise SystemExit(1)

df["y"] = (df["label"] == "false_alarm").astype(int)
X = df[["conf", "duration"]]
train_X, test_X, train_y, test_y = train_test_split(X, df["y"], test_size=0.5, random_state=0, stratify=df["y"])


def score(judge, X, y):
    """判斷器考一次：分數 ≥ high 算「叫人」，和值班的人的答案比。"""
    p = judge["model"].predict_proba(X)[:, list(judge["model"].classes_).index(1)]
    return round(float(((p >= judge["high"]).astype(int) == y.values).mean()), 2)


def rule_score(X, y):
    """還沒有判斷器時，平台用的規則：信心值 ≥ 0.8 就叫人。"""
    return round(float(((X["conf"] >= 0.8).astype(int) == y.values).mean()), 2)


new = {"model": DecisionTreeClassifier(max_depth=2, random_state=0).fit(train_X, train_y), "high": 0.7, "low": 0.3}
new_score = score(new, test_X, test_y)
if JUDGE.exists():
    old_score = score(joblib.load(JUDGE), test_X, test_y)
    print("考卷", len(test_X), "筆：舊判斷器答對", old_score, "；新判斷器答對", new_score)
else:
    old_score = rule_score(test_X, test_y)
    print("考卷", len(test_X), "筆：舊的（規則：信心值 ≥ 0.8）答對", old_score, "；新判斷器答對", new_score)

if new_score > old_score:
    if JUDGE.exists():
        shutil.copy(JUDGE, JUDGE.with_name("judge_old.joblib"))
    joblib.dump(new, JUDGE)
    print("新的比較好 → 換上去（舊的留在 judge_old.joblib）")
else:
    print("新的沒有比較好 → 不換")
