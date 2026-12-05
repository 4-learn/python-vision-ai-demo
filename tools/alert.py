"""黑盒子：送告警事件給舊平台（platform/platform_db.py）。

    make_event(camera, sec, conf, duration)   做成舊平台要的事件格式
    send(url, event)                          POST /events，回傳 alert_status（連不上會報錯）
"""
import requests


def make_event(camera, sec, conf, duration):
    return {"event_type": "no_helmet",
            "location": camera,
            "source": camera,
            "confidence": conf,
            "detail": {"sec": sec, "duration": duration}}


def send(url, event, api_key="dev-device"):
    r = requests.post(url + "/events", json=event,
                      headers={"X-API-Key": api_key}, timeout=5)
    r.raise_for_status()
    return r.json()["alert_status"]
