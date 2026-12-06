"""tests/ 共用的工具：開關平台、server、worker，確定起來的是自己的程式。

Mac、Windows、Linux 都一樣（不用 bash）。學生不用看這個檔。
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import config  # noqa: E402

PY = sys.executable
PLATFORM_DIR = ROOT / "story" / "my" / "platform"
JUDGE_FIXTURE = ROOT / "tests" / "fixtures" / "judge-a1-7.joblib"


def out_dir(app):
    d = ROOT / "story" / "my" / ("test-" + str(app).replace("/", "_").replace("\\", "_"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def port_free(port):
    """port 沒人用就回傳 True。剛關掉的 server 可能還在收尾：等最多 30 秒。"""
    for i in range(60):
        s = socket.socket()
        if os.name != "nt":
            # 和 uvicorn 一樣：剛關掉的連線（TIME_WAIT）不算佔用（Windows 的這個選項意思不同，不設）
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
            s.close()
            return True
        except OSError:
            s.close()
            time.sleep(0.5)
    print("✗ port", port, "已經有程式在用（常見：上一門課的 platform_db.py 還開著、或上次的 uvicorn 沒關）")
    print("  查是誰：Mac／Linux 用 lsof -i :" + str(port) + "；Windows 用 netstat -ano | findstr :" + str(port))
    print("  先關掉它，或改 config.py 的 SERVER_PORT／PLATFORM_PORT 換一個數字")
    return False


def start(args, log, env=None):
    """在背景開一個程式，輸出寫進 log。"""
    e = dict(os.environ)
    e["PYTHONIOENCODING"] = "utf-8"
    e["PYTHONUNBUFFERED"] = "1"
    if env:
        e.update(env)
    f = open(log, "w", encoding="utf-8")
    return subprocess.Popen([PY] + args, stdout=f, stderr=subprocess.STDOUT, env=e, cwd=ROOT)


def stop(procs):
    for p in procs:
        if p.poll() is None:
            p.terminate()
    for p in procs:
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()


def wait_ok(url, name, log, seconds=120):
    """等到 url 回 200。"""
    for i in range(seconds):
        try:
            if requests.get(url, timeout=2).status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    print("✗", name, "沒有起來，看", log, "：")
    print(tail(log, 5))
    return False


def tail(path, n):
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return ""
    return "\n".join("    " + x for x in lines[-n:])


def grep(path, word):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return []
    return [x for x in text.splitlines() if word in x]


def reset_platform(judge=True):
    PLATFORM_DIR.mkdir(parents=True, exist_ok=True)
    db = PLATFORM_DIR / "events.db"
    if db.exists():
        db.unlink()
    j = PLATFORM_DIR / "judge.joblib"
    if judge:
        shutil.copy(JUDGE_FIXTURE, j)
    elif j.exists():
        j.unlink()


def start_all(app, out, env=None):
    """開平台和 server，兩個都回 200 才回傳；失敗就結束整個程式。"""
    if not port_free(config.PLATFORM_PORT) or not port_free(config.SERVER_PORT):
        sys.exit(1)
    p1 = start(["-m", "uvicorn", "--app-dir", "platform", "platform_db:app",
                "--port", str(config.PLATFORM_PORT)], out / "platform.log", env)
    p2 = start(["-m", "uvicorn", "--app-dir", str(app), "main:app",
                "--port", str(config.SERVER_PORT)], out / "server.log", env)
    procs = [p1, p2]
    if not wait_ok(config.PLATFORM + "/summary", "平台（" + str(config.PLATFORM_PORT) + "）", out / "platform.log") \
            or not wait_ok(config.SERVER + "/health", "server（" + str(config.SERVER_PORT) + "）", out / "server.log"):
        stop(procs)
        sys.exit(1)
    return procs


def warmup():
    """先送一張：第一次推論比較慢，不算進結果。"""
    from tools import cam
    from tools.paths import VIDEO
    sec, jpg = next(cam.read_video(VIDEO))
    print("暖機", cam.send_photo(config.SERVER + "/upload", "warmup", 0, jpg, timeout=120))


def summary():
    try:
        return requests.get(config.PLATFORM + "/summary", timeout=5).json()
    except requests.exceptions.RequestException:
        return {}


def run_cam(cameras, out, script="fake_cam.py", extra=()):
    """每台攝影機一個 fake_cam，一起送，等全部送完。"""
    procs = []
    for c in cameras:
        procs.append(start([script, c] + list(extra), out / ("cam-" + c + ".log")))
    for p in procs:
        p.wait()


def count_codes(log):
    """fake_cam 的 log：每種狀態碼幾張。"""
    count = {}
    for line in grep(log, "→"):
        code = line.split("→")[-1].strip()
        count[code] = count.get(code, 0) + 1
    return count


def verdict(got, cameras, expect, loads=1):
    """對答案：每台攝影機都應該是 expect=(筆數, open, pending_review)。"""
    n = len(cameras)
    events, opened, review = expect
    count = got.get("alert_status", {})
    same = (got.get("events") == events * n and count.get("open") == opened * n
            and count.get("pending_review") == review * n)
    print("== 對答案")
    print("你的：  " + json.dumps(got, ensure_ascii=False))
    print("解答：  每台", events, "筆、open", opened, "、pending_review", review, "（", n, "台）")
    if same and loads <= 1:
        print("✓ 修好了：數字和解答一樣" + ("，模型只載入 1 次" if loads == 1 else ""))
        return True
    if same:
        print("✗ 還沒修好：數字和解答一樣，但模型載入了", loads, "次（應該只有 1 次）：每張都在重新載模型")
        return False
    print("✗ 還沒修好：和解答不一樣（看上面的持續秒數、open 幾次）")
    return False
