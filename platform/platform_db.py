"""舊平台：綜合 Workshop 2 那份 platform_db.py，邏輯原封不動。

啟動（在 repo 根目錄）：
    python -m uvicorn --app-dir platform platform_db:app --port 8001

和原本只差兩個地方：
  1. port 改成 8001（8000 留給收照片的 server）
  2. 資料庫、判斷器放在 story/my/platform/
"""
from pathlib import Path

import joblib
import pandas as pd
import sklearn.tree  # noqa: F401  判斷器要用；啟動時先載好（Mac 第一次載很慢，不要拖到第一筆事件才載）
from fastapi import FastAPI, Header, HTTPException
from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "story" / "my" / "platform"
DATA.mkdir(parents=True, exist_ok=True)
DB = DATA / "events.db"
JUDGE = DATA / "judge.joblib"
CARE_JUDGE = DATA / "care_judge.joblib"     # Action 4-7：照護機構的判斷器（看寬高比、躺了幾秒）

DB_URL = "sqlite:///" + str(DB)      # 換成 postgresql://帳號:密碼@主機/資料庫 就是 PostgreSQL
engine = create_engine(DB_URL)
Base = declarative_base()


class Event(Base):
    """資料庫裡的 events 表格：一筆事件一列。"""
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    camera = Column(String)             # 哪一台（新加的欄位，原本只有一台）
    sec = Column(Float)                 # 影片第幾秒
    conf = Column(Float)                # 信心值
    duration = Column(Float)            # 已經持續幾秒
    alert_status = Column(String)       # open／pending_review／None
    kind = Column(String, default="")   # Action 3、4：事件種類（no_helmet／defect／fall）
    wide = Column(Float, default=0)     # Action 4：框的寬 ÷ 高


Base.metadata.create_all(engine)

app = FastAPI(title="告警平台（資料庫版）")


def decide_defect(conf):
    """Action 3-7：瑕疵不用等持續秒數，只看信心值。"""
    if conf >= 0.5:
        return "open"
    if conf >= 0.3:
        return "pending_review"
    return None


def decide_care(wide, duration):
    """Action 4-7：有照護判斷器就聽它；沒有就用規則：躺超過 3 秒、框是橫的。"""
    if CARE_JUDGE.exists():
        j = joblib.load(CARE_JUDGE)
        X = pd.DataFrame([[wide, duration]], columns=["wide", "duration"])
        classes = list(j["model"].classes_)
        if 1 not in classes:                    # 練的時候全部是誤報：判斷器只會說「不用叫」
            return None
        score = j["model"].predict_proba(X)[0, classes.index(1)]
        if score >= j["high"]:
            return "open"
        if score >= j["low"]:
            return "pending_review"
        return None
    if duration >= 3:
        return "open"
    return "pending_review"


def decide(conf, duration):
    """有判斷器就聽判斷器，沒有就用 12 的規則（信心值 0.8／0.5）。"""
    if JUDGE.exists():
        j = joblib.load(JUDGE)
        X = pd.DataFrame([[conf, duration]], columns=["conf", "duration"])
        score = j["model"].predict_proba(X)[0, 1]
        if score >= j["high"]:
            return "open"
        if score >= j["low"]:
            return "pending_review"
        return None
    if conf >= 0.8:
        return "open"
    if conf >= 0.5:
        return "pending_review"
    return None


@app.post("/events")
def receive_event(event: dict, x_api_key: str = Header(default="")):
    if x_api_key != "dev-device":
        raise HTTPException(status_code=401, detail="缺少或錯誤的 API Key")
    conf = event["confidence"]
    duration = event["detail"]["duration"]
    if event.get("event_type") == "fall":
        status = decide_care(event["detail"]["wide"], duration)   # Action 4-7：照護機構
    elif event.get("event_type") == "defect":
        status = decide_defect(conf)              # Action 3-7：瑕疵另一套規則
    else:
        status = decide(conf, duration)
    with Session(engine) as db:
        db.add(Event(camera=event.get("source", ""), sec=event["detail"]["sec"], conf=conf,
                     duration=duration, alert_status=status, kind=event.get("event_type", ""),
                     wide=event["detail"].get("wide", 0)))
        db.commit()
    return {"status": "received", "alert_status": status}


@app.get("/events")
def list_events():
    with Session(engine) as db:
        rows = db.query(Event).all()
        return [{"id": e.id, "camera": e.camera, "sec": e.sec, "conf": e.conf, "kind": e.kind, "wide": e.wide,
                 "duration": e.duration, "alert_status": e.alert_status} for e in rows]


@app.get("/summary")
def summary():
    """方便對答案：一共幾筆、各種結果幾筆。"""
    with Session(engine) as db:
        rows = db.query(Event).all()
    count = {}
    by_camera = {}
    for e in rows:
        key = e.alert_status or "只記錄"
        count[key] = count.get(key, 0) + 1
        cam = by_camera.setdefault(e.camera, {"events": 0})
        cam["events"] = cam["events"] + 1
        cam[key] = cam.get(key, 0) + 1
    return {"events": len(rows), "alert_status": count, "by_camera": by_camera}
