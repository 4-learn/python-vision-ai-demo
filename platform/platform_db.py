"""舊平台：綜合 Workshop 2 那份 platform_db.py，邏輯原封不動。

啟動（在 repo 根目錄）：
    python -m uvicorn --app-dir platform platform_db:app --port 8001

和原本只差兩個地方：
  1. port 改成 8001（8000 留給收照片的 server）
  2. 資料庫、判斷器放在 story/my/platform/
"""
import os
from pathlib import Path

import joblib
import pandas as pd
import sklearn.tree  # noqa: F401  判斷器要用；啟動時先載好（Mac 第一次載很慢，不要拖到第一筆事件才載）
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "story" / "my" / "platform"
DATA.mkdir(parents=True, exist_ok=True)
DB = DATA / "events.db"
JUDGE = DATA / "judge.joblib"
CARE_JUDGE = DATA / "care_judge.joblib"     # Action 4-7：照護機構的判斷器（看寬高比、躺了幾秒）

# Action 5-1：資料庫只換這一行。環境變數 DB_URL 有寫就用它（PostgreSQL），沒寫就用 SQLite 檔案
DB_URL = os.environ.get("DB_URL", "sqlite:///" + str(DB))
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
    label = Column(String, default="")  # Action 5-5：值班的人按的：confirmed（真的）／false_alarm（誤報）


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
        rows = sorted(rows, key=lambda e: e.id)
        return [{"id": e.id, "camera": e.camera, "sec": e.sec, "conf": e.conf, "kind": e.kind, "wide": e.wide,
                 "duration": e.duration, "alert_status": e.alert_status, "label": e.label or ""} for e in rows]


LABELS = ("confirmed", "false_alarm")


@app.patch("/events/{event_id}")
def label_event(event_id: int, body: dict):
    """Action 5-5：看板按「確認」或「誤報」。"""
    label = body.get("label", "")
    if label not in LABELS:
        raise HTTPException(status_code=400, detail="label 只能是 confirmed 或 false_alarm")
    with Session(engine) as db:
        e = db.get(Event, event_id)
        if e is None:
            raise HTTPException(status_code=404, detail="沒有這一筆")
        e.label = label
        db.commit()
        return {"id": e.id, "label": e.label}


# ---- Action 5-2：攝影機心跳 ----
import time as _time

last_seen = {}          # {攝影機: 最後一次收到心跳的時間（time.time()）}
OFFLINE_AFTER = 10      # 超過幾秒沒心跳，就算離線


@app.post("/heartbeat")
def heartbeat(body: dict, x_api_key: str = Header(default="")):
    if x_api_key != "dev-device":
        raise HTTPException(status_code=401, detail="缺少或錯誤的 API Key")
    last_seen[body["camera"]] = _time.time()
    return {"ok": True}


@app.get("/cameras")
def cameras():
    """每台攝影機多久沒心跳、算不算離線。"""
    now = _time.time()
    out = {}
    for cam, t in last_seen.items():
        ago = round(now - t, 1)
        out[cam] = {"seconds_ago": ago, "offline": ago > OFFLINE_AFTER}
    return out


@app.get("/db")
def which_db():
    """Action 5-1：現在用的是哪一種資料庫（不印密碼）。"""
    return {"db": engine.url.get_backend_name()}


@app.get("/")
def dashboard():
    """Action 5-5：看板（原生 HTML＋JavaScript，不用框架）。"""
    return FileResponse(Path(__file__).parent / "dashboard.html")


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
