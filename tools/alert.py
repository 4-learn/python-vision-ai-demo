"""黑盒子：送告警事件給舊平台（platform/platform_db.py）。

    make_event(camera, sec, conf, duration)   做成舊平台要的事件格式
    make_defect_event(camera, sec, kind, conf) Action 3-7：瑕疵事件（duration 固定 0：瑕疵不用等持續秒數）
    make_fall_event(camera, sec, pid, wide, duration)  Action 4-7：疑似倒下（軀幹 > 60 度）
    send(url, event)                          POST /events，回傳 alert_status（連不上會報錯）
"""
import requests


def make_event(camera, sec, conf, duration):
    return {"event_type": "no_helmet",
            "location": camera,
            "source": camera,
            "confidence": conf,
            "detail": {"sec": sec, "duration": duration}}


def make_defect_event(camera, sec, kind, conf):
    return {"event_type": "defect",
            "location": camera,
            "source": camera,
            "confidence": conf,
            "detail": {"sec": sec, "duration": 0, "kind": kind}}


def make_fall_event(camera, sec, pid, wide, duration):
    return {"event_type": "fall",
            "location": camera,
            "source": camera,
            "confidence": 1.0,
            "detail": {"sec": sec, "duration": duration, "person": pid, "wide": wide}}


def send(url, event, api_key="dev-device"):
    r = requests.post(url + "/events", json=event,
                      headers={"X-API-Key": api_key}, timeout=5)
    r.raise_for_status()
    return r.json()["alert_status"]
