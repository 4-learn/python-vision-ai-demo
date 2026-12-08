"""對答案：一行開好平台、server（和 worker），讓 fake_cam 送照片，最後印 ✓ 或 ✗。

Mac、Windows、Linux 都是同一行（在 repo 根目錄）：

    python tests/check.py story/a1-7                  Action 1：server 自己偵測
    python tests/check.py corpses/a1-7                屍體也一樣跑
    python tests/check.py story/a2-1 --race 4         Action 2-1、2-2：4 台一起送，量會不會卡
    python tests/check.py story/a2-4 --workers 1      Action 2-4 以後：有 worker.py 的
    python tests/check.py story/a2-7 --workers 2 --cameras cam-01 cam-04 --onnx
    python tests/check.py story/a1-7 --webcam 30      路線 A：用筆電鏡頭拍 30 秒（沒有標準答案）
    python tests/check.py story/a1-7 --fresh          從頭來：沒有判斷器 → fit → 再跑一次

Action 2-4 以後要先開 RabbitMQ：
    docker run -d --name vision-mq -p 5672:5672 -p 15672:15672 rabbitmq:4-management
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as h  # noqa: E402
import config  # noqa: E402

# 每台攝影機的解答：(筆數, open, pending_review)
ANSWER_PT = (25, 16, 9)
ANSWER_ONNX = (24, 16, 8)


def basic(app, cameras, expect):
    """Action 1：平台＋server（自己偵測）＋fake_cam。"""
    out = h.out_dir(app)
    h.reset_platform(judge=True)
    procs = h.start_all(app, out)
    try:
        h.warmup()
        t0 = time.time()
        h.run_cam(cameras, out)
        print("== fake_cam（" + str(round(time.time() - t0)) + " 秒）")
        for c in cameras:
            print(c, h.count_codes(out / ("cam-" + c + ".log")))
        got = h.summary()
    finally:
        h.stop(procs)
    show_server(out / "server.log")
    loads = len(h.grep(out / "server.log", "載入模型"))
    print("載入模型次數：", loads)
    return h.verdict(got, cameras, expect, loads)


def show_server(log):
    print("== server 印出來的（前 12 行）")
    lines = h.grep(log, "秒，持續")
    for x in lines[:12]:
        print(x)
    errors = [x for x in h.grep(log, "Error") if "Traceback" not in x][:3]
    for x in errors:
        print(x)


def fresh(app):
    """從頭來：平台沒有判斷器 → fake_cam → fit_judge → 清掉事件 → fake_cam 再一次。"""
    out = h.out_dir(app)
    h.reset_platform(judge=False)
    procs = h.start_all(app, out)
    try:
        print("== 第一輪：平台沒有判斷器（只看信心值 0.8／0.5）")
        h.run_cam(["cam-99"], out)
        print(h.summary())
    finally:
        h.stop(procs)
    print("== fit 判斷器")
    r = subprocess.run([h.PY, "platform/fit_judge.py"], cwd=h.ROOT)
    if r.returncode != 0:
        return False
    (h.PLATFORM_DIR / "events.db").unlink()
    procs = h.start_all(app, out)
    try:
        print("== 第二輪：平台改用判斷器")
        h.run_cam(["cam-99"], out)
        got = h.summary()
    finally:
        h.stop(procs)
    show_server(out / "server.log")
    return h.verdict(got, ["cam-99"], ANSWER_PT)


def race(app, n):
    """Action 2-1、2-2：n 台一起送，看 /health 會不會被卡住。"""
    out = h.out_dir(app)
    h.reset_platform(judge=True)
    procs = h.start_all(app, out)
    try:
        h.warmup()
        print("== " + str(app) + "，" + str(n) + " 台一起送")
        subprocess.run([h.PY, "race.py", str(n)], cwd=h.ROOT)
    finally:
        h.stop(procs)
    return True


def with_workers(app, n, cameras, expect):
    """Action 2-4 以後：平台＋server（只放 queue）＋n 個 worker。"""
    from tools import mq
    out = h.out_dir(app)
    h.reset_platform(judge=True)
    env = {"WORKERS": str(n), "MQ_COUNT": "1"}
    os.environ["WORKERS"] = str(n)
    mq.WORKERS = n
    try:
        mq.purge()
    except Exception:
        print("✗ 連不上 RabbitMQ：先 docker run（看這支程式最上面的說明）")
        return False
    procs = h.start_all(app, out, env)
    workers = []
    for i in range(n):
        workers.append(h.start([str(Path(app) / "worker.py"), str(i)], out / ("worker" + str(i) + ".log"), env))
    try:
        for t in range(60):
            ready = 0
            for i in range(n):
                if h.grep(out / ("worker" + str(i) + ".log"), "等 photos"):
                    ready = ready + 1
            if ready == n:
                break
            time.sleep(1)
        t0 = time.time()
        h.run_cam(cameras, out)
        sent = round(time.time() - t0)
        total = 108 * len(cameras)               # fake_cam 每台送 108 張
        last = -1
        still = 0
        for t in range(900):
            time.sleep(1)
            acked = 0
            for i in range(n):
                acked = acked + len(h.grep(out / ("worker" + str(i) + ".log"), "[mq] 做完"))
            if acked >= total:
                break
            if acked == last:
                still = still + 1
            else:
                still = 0
            last = acked
            if still >= 30:
                left, busy = queue_state()
                print("✗ queue 卡住了：做完", acked, "／", total, "張；還有", left, "張在排隊、", busy,
                      "張拿走了沒 ack，30 秒都沒變")
                break
        done = round(time.time() - t0)
        got = h.summary()
    finally:
        h.stop(workers + procs)
    print("== " + str(app) + "：" + str(n) + " 個 worker，攝影機：" + " ".join(cameras))
    print("fake_cam 送完：", sent, "秒（server 只放 queue，所以很快）")
    print("queue 清空：  ", done, "秒（worker 全部做完）")
    for i in range(n):
        log = out / ("worker" + str(i) + ".log")
        print("worker", i, "處理了", len(h.grep(log, "秒，持續")), "筆事件")
        for x in h.grep(log, "Error")[:2]:
            print("   ", x)
    return h.verdict(got, cameras, expect)


def queue_state():
    """(還在排隊幾張, 拿走了還沒 ack 幾張)：直接問 RabbitMQ，不用管理網頁的數字（那個會慢 5 秒）。"""
    from tools import mq
    import pika
    conn = mq.connect()
    ch = conn.channel()
    left = 0
    busy = 0
    for i in range(mq.WORKERS):
        q = ch.queue_declare(queue=mq.queue_name(i), durable=True)
        left = left + q.method.message_count
    conn.close()
    # 拿走了沒 ack 的：管理網頁才看得到；數字會慢一點，只用來判斷「卡住」
    try:
        import requests
        for q in requests.get("http://localhost:15672/api/queues", auth=("guest", "guest"), timeout=5).json():
            if q["name"].startswith("photos."):
                busy = busy + q.get("messages_unacknowledged", 0)
    except Exception:
        pass
    return left, busy


def writers(script, db_url):
    """Action 5-1：開平台（指定 DB_URL）→ 跑 many_writers.py → 關平台。"""
    out = h.out_dir(script)
    h.reset_platform(judge=False)
    env = {}
    if db_url:
        # db_url 可以是網址，也可以是 start_platform.sh：照它寫的環境變數名稱設（屍體就是名稱寫錯）
        if db_url.endswith(".sh"):
            for line in open(db_url, encoding="utf-8"):
                if line.strip() and not line.startswith("#") and "=" in line.split()[0]:
                    k, v = line.split()[0].split("=", 1)
                    env[k] = v
        else:
            env["DB_URL"] = db_url
    if not h.port_free(config.PLATFORM_PORT):
        return False
    p = h.start(["-m", "uvicorn", "--app-dir", "platform", "platform_db:app", "--port", str(config.PLATFORM_PORT),
                 "--workers", "4"], out / "platform.log", env)
    try:
        if not h.wait_ok(config.PLATFORM + "/summary", "平台", out / "platform.log"):
            return False
        r = subprocess.run([h.PY, script], cwd=h.ROOT, capture_output=True, text=True, timeout=600)
        print(r.stdout.strip())
        errs = [x for x in h.grep(out / "platform.log", "Error") if "Traceback" not in x]
        print("平台的錯誤訊息：", len(errs), "行", errs[-1][:120] if errs else "")
        if db_url and "postgresql" not in r.stdout:
            print("✗ 還沒修好：平台沒有用 PostgreSQL（環境變數沒設對，平台默默用回 SQLite）")
            return False
        if "失敗 0 筆" not in r.stdout:
            print("✗ 還沒修好：有事件沒寫進去")
            return False
        print("✓ 修好了：用 PostgreSQL，1600 筆全部寫進去")
        return True
    finally:
        h.stop([p])


def with_platform(script):
    """5-2、5-5：只開平台（SQLite，乾淨的），跑一支程式。"""
    out = h.out_dir(script)
    h.reset_platform(judge=False)
    if not h.port_free(config.PLATFORM_PORT):
        return False
    p = h.start(["-m", "uvicorn", "--app-dir", "platform", "platform_db:app", "--port", str(config.PLATFORM_PORT)],
                out / "platform.log")
    try:
        if not h.wait_ok(config.PLATFORM + "/summary", "平台", out / "platform.log"):
            return False
        r = subprocess.run([h.PY, script], cwd=h.ROOT, capture_output=True, text=True, timeout=300)
        print(r.stdout.strip())
        print(r.stderr.strip()[-300:])
        return r.returncode == 0
    finally:
        h.stop([p])


def with_server(script, app):
    """5-4：只開這一格的 server，跑一支程式。"""
    out = h.out_dir(script)
    if not h.port_free(config.SERVER_PORT):
        return False
    p = h.start(["-m", "uvicorn", "--app-dir", app, "main:app", "--port", str(config.SERVER_PORT)], out / "server.log")
    try:
        if not h.wait_ok(config.SERVER + "/health", "server", out / "server.log"):
            return False
        r = subprocess.run([h.PY, script], cwd=h.ROOT, capture_output=True, text=True, timeout=300)
        print(r.stdout.strip())
        return r.returncode == 0
    finally:
        h.stop([p])


def homework(folder):
    """Homework：沒有判斷器 → 送 cam-01 → 假裝值班的人按 label → retrain 比新舊。"""
    out = h.out_dir(folder)
    h.reset_platform(judge=True)
    procs = h.start_all("story/a1-7", out)
    try:
        h.warmup()
        h.run_cam(["cam-01"], out)
        time.sleep(2)
        for name in ("label_like_a_human.py", "retrain.py"):
            r = subprocess.run([h.PY, str(Path(folder) / name)], cwd=h.ROOT, capture_output=True, text=True, timeout=300)
            print(r.stdout.strip(), r.stderr.strip()[-300:])
    finally:
        h.stop(procs)
    print("解答：舊判斷器 0.85、新判斷器 0.62 → 新的沒有比較好 → 不換")
    if "答對 0.85 ；新判斷器答對 0.62" in r.stdout and "不換" in r.stdout:
        print("✓ 修好了：重練之後有比新舊，沒有亂換")
        return True
    print("✗ 還沒修好：和解答不一樣（看 label 怎麼變成 0／1）")
    return False


PG = "postgresql://vision:vision@localhost:5433/vision"


def prod(app):
    """Action 5-7：PostgreSQL 平台＋上線版 server＋兩種 worker；兩台好攝影機、一個壞人、一張壞照片。"""
    import requests
    from sqlalchemy import create_engine, text
    from tools import mq
    out = h.out_dir(app)
    h.reset_platform(judge=True)
    try:
        create_engine(PG).connect().execute(text("DROP TABLE IF EXISTS events")).connection.commit()
    except Exception as e:
        print("✗ 連不上 PostgreSQL（看 5-1 的 docker run）：", type(e).__name__)
        return False
    try:
        mq.purge_lines(("helmet", "care", "dead"))
    except Exception:
        print("✗ 連不上 RabbitMQ：先 docker run（看 2-2）")
        return False
    env = {"MQ_COUNT": "1", "DB_URL": PG}
    procs = h.start_all(app, out, env)
    workers = [h.start([str(Path(app) / "helmet_worker.py")], out / "helmet.log", env),
               h.start([str(Path(app) / "care_worker.py")], out / "care.log", env)]
    try:
        for t in range(90):
            if h.grep(out / "helmet.log", "等 photos") and h.grep(out / "care.log", "等 photos"):
                break
            time.sleep(1)
        # 壞人：沒鑰匙、冒充別台
        url = config.SERVER + "/upload"
        bad = []
        for key in ("", "k-cam02-91c4"):
            bad.append(requests.post(url, data=b"\xff\xd8xx", headers={"Content-Type": "image/jpeg",
                       "X-Camera-Id": "cam-01", "X-API-Key": key}).status_code)
        # 一張開頭像 JPEG、內容壞掉的照片（過得了門口，worker 解不開）
        broken = requests.post(url, data=b"\xff\xd8" + b"broken" * 100, headers={"Content-Type": "image/jpeg",
                               "X-Camera-Id": "cam-01", "X-API-Key": "k-cam01-7f3a", "X-Sec": "99"}).status_code
        print("壞人：", bad, "；壞照片：", broken)
        cams = [h.start(["fake_cam.py", "cam-01"], out / "cam-cam-01.log", {"CAM_KEY": "k-cam01-7f3a", "CAM_FPS": "4"}),
                h.start(["fake_care_cam.py", "room-a", "fall"], out / "cam-room-a.log", {"CAM_KEY": "k-rooma-2b8e", "CAM_FPS": "2"})]
        for p in cams:
            p.wait()
        codes = {}
        for name in ("cam-cam-01.log", "cam-room-a.log"):
            for line in h.grep(out / name, "→"):
                k = line.split("→")[-1].strip()
                codes[k] = codes.get(k, 0) + 1
        print("兩台攝影機送出的結果：", codes)
        total = codes.get("200", 0) + 1
        last = -1
        still = 0
        for t in range(600):
            time.sleep(1)
            done = len(h.grep(out / "helmet.log", "[mq] 做完")) + len(h.grep(out / "care.log", "[mq] 做完"))
            if done >= total:
                break
            still = still + 1 if done == last else 0
            last = done
            if still >= 30:
                print("✗ queue 卡住了：做完", done, "／", total, "張，30 秒都沒變")
                break
        got = h.summary()
        db = requests.get(config.PLATFORM + "/db").json()["db"]
        cams_seen = requests.get(config.PLATFORM + "/cameras").json()
        dead = mq.count_line("dead")
    finally:
        h.stop(workers + procs)
    by = got.get("by_camera", {})
    print("平台資料庫：", db)
    print("cam-01：", by.get("cam-01"))
    print("room-a：", by.get("room-a"))
    print("心跳：", sorted(cams_seen))
    print("photos.dead：", dead, "張")
    helmet = by.get("cam-01", {})
    room = by.get("room-a", {})
    ok = (db == "postgresql" and bad == [401, 401] and codes.get("200") == 108 + 25
          and helmet.get("events") == 25 and helmet.get("open") == 16 and helmet.get("pending_review") == 9
          and room.get("events") == 16 and dead == 1 and sorted(cams_seen) == ["cam-01", "room-a"])
    print("解答：PostgreSQL；壞人 [401, 401]；133 張全部 200；cam-01 25 筆（open 16、pending_review 9）；"
          "room-a 16 筆；心跳 cam-01、room-a；photos.dead 1 張")
    if ok:
        print("✓ 修好了：上線版每一層都對")
    else:
        print("✗ 還沒修好：和解答不一樣（一層一層對：資料庫、門口、queue、worker、心跳）")
    return ok


def lines(app):
    """Action 3-7：安全帽線（fake_cam cam-01）＋瑕疵線（fake_defect_cam line-a）一起送，對兩條線的答案。"""
    from tools import mq
    out = h.out_dir(app)
    h.reset_platform(judge=True)
    env = {"MQ_COUNT": "1"}
    try:
        mq.purge_lines()
    except Exception:
        print("✗ 連不上 RabbitMQ：先 docker run（看 2-2）")
        return False
    procs = h.start_all(app, out, env)
    workers = [h.start([str(Path(app) / "helmet_worker.py")], out / "helmet.log", env),
               h.start([str(Path(app) / "defect_worker.py")], out / "defect.log", env)]
    try:
        for t in range(90):
            if h.grep(out / "helmet.log", "等 photos") and h.grep(out / "defect.log", "等 photos"):
                break
            time.sleep(1)
        cams = [h.start(["fake_cam.py", "cam-01"], out / "cam-cam-01.log"),
                h.start(["fake_defect_cam.py", "line-a"], out / "cam-line-a.log")]
        for p in cams:
            p.wait()
        last = -1
        still = 0
        for t in range(900):
            time.sleep(1)
            done = len(h.grep(out / "helmet.log", "[mq] 做完")) + len(h.grep(out / "defect.log", "[mq] 做完"))
            if done >= 108 + 50:
                break
            still = still + 1 if done == last else 0
            last = done
            if still >= 30:
                print("✗ queue 卡住了：做完", done, "／ 158 張，30 秒都沒變")
                break
        got = h.summary()
    finally:
        h.stop(workers + procs)
    by = got.get("by_camera", {})
    print("== 兩條線")
    print("安全帽線 cam-01：", by.get("cam-01"), "（worker 處理", len(h.grep(out / "helmet.log", "持續")), "筆）")
    print("瑕疵線   line-a：", by.get("line-a"), "（worker 處理", len(h.grep(out / "defect.log", "瑕疵")), "筆）")
    helmet = by.get("cam-01", {})
    defect = by.get("line-a", {})
    ok = (helmet.get("events") == 25 and helmet.get("open") == 16 and helmet.get("pending_review") == 9
          and defect.get("events") == LINE_A[0] and defect.get("open") == LINE_A[1]
          and defect.get("pending_review") == LINE_A[2])
    print("解答：cam-01 25 筆（open 16、pending_review 9）；line-a", LINE_A[0], "筆（open", LINE_A[1], "、pending_review", LINE_A[2], "）")
    if ok:
        print("✓ 修好了：兩條線的數字都和解答一樣")
    else:
        print("✗ 還沒修好：和解答不一樣（看哪一條線的數字不對）")
    return ok


def care_round(app, out, label):
    """開平台、server、care_worker；兩台照護攝影機送完；回傳平台的 summary。"""
    from tools import mq
    env = {"MQ_COUNT": "1"}
    mq.purge_lines(("care",))
    procs = h.start_all(app, out, env)
    worker = h.start([str(Path(app) / "care_worker.py")], out / ("care-" + label + ".log"), env)
    try:
        for t in range(90):
            if h.grep(out / ("care-" + label + ".log"), "等 photos"):
                break
            time.sleep(1)
        cams = [h.start(["fake_care_cam.py", "room-a", "fall"], out / "cam-room-a.log"),
                h.start(["fake_care_cam.py", "room-b", "shoelace"], out / "cam-room-b.log")]
        for p in cams:
            p.wait()
        total = 25 + 25
        last = -1
        still = 0
        for t in range(600):
            time.sleep(1)
            done = len(h.grep(out / ("care-" + label + ".log"), "[mq] 做完"))
            if done >= total:
                break
            still = still + 1 if done == last else 0
            last = done
            if still >= 30:
                print("✗ queue 卡住了：做完", done, "／", total, "張，30 秒都沒變")
                break
        return h.summary()
    finally:
        h.stop([worker] + procs)


def care(app):
    """Action 4-7：沒有照護判斷器跑一次（規則）→ fit → 有判斷器再跑一次，看誤報有沒有變少。"""
    out = h.out_dir(app)
    h.reset_platform(judge=True)
    care_judge = h.PLATFORM_DIR / "care_judge.joblib"
    if care_judge.exists():
        care_judge.unlink()
    try:
        from tools import mq
        mq.purge_lines(("care",))
    except Exception:
        print("✗ 連不上 RabbitMQ：先 docker run（看 2-2）")
        return False
    print("== 第一輪：沒有照護判斷器（規則：躺 ≥ 3 秒 open，其他 pending_review）")
    first = care_round(app, out, "1")
    print(first.get("by_camera"))
    print("== fit 照護判斷器")
    r = subprocess.run([h.PY, str(Path(app) / "fit_care_judge.py")], cwd=h.ROOT, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr[-500:])
        return False
    (h.PLATFORM_DIR / "events.db").unlink()
    print("== 第二輪：有照護判斷器")
    second = care_round(app, out, "2")
    by = second.get("by_camera", {})
    print(by)
    a = by.get("room-a", {})
    b = by.get("room-b", {})
    ok = (a.get("events") == CARE_A[0] and a.get("open") == CARE_A[1] and b.get("open", 0) == 0
          and b.get("events") == CARE_B)
    print("解答：room-a", CARE_A[0], "筆、open", CARE_A[1], "；room-b（綁鞋帶）", CARE_B, "筆、open 0")
    if ok:
        print("✓ 修好了：跌倒有叫人，綁鞋帶不叫")
    else:
        print("✗ 還沒修好：和解答不一樣（看 room-a 有沒有 open、room-b 有沒有誤報）")
    return ok


CARE_A = (16, 14)  # room-a（fall.mp4）：疑似倒下 16 筆、open 14（4-learn 實測）
CARE_B = 12        # room-b（shoelace.mp4）：疑似倒下 12 筆，有判斷器後 open 0


LINE_A = (26, 22, 4)   # 瑕疵線 line-a：筆數、open、pending_review（models/defect-best.pt，4-learn 實測）


def webcam(app, seconds, fake):
    """路線 A：筆電鏡頭拍 seconds 秒。沒有標準答案：看有沒有收到事件、有沒有分流。"""
    out = h.out_dir("webcam")
    h.reset_platform(judge=True)
    procs = h.start_all(app, out)
    try:
        h.warmup()
        args = ["webcam_cam.py", "cam-web", "0", str(seconds)]
        if fake:
            args = ["tests/fake_webcam.py"] + args
        p = h.start(args, out / "cam.log")
        p.wait()
        got = h.summary()
    finally:
        h.stop(procs)
    log = out / "cam.log"
    print("== webcam_cam.py 拍", seconds, "秒")
    print(h.grep(log, "共送")[-1:] or h.tail(log, 5))
    print(h.count_codes(log))
    show_server(out / "server.log")
    print("== 平台：", got)
    print("（真的鏡頭沒有標準答案：有收到事件、有 open 也有 pending_review 就對了）")
    return True


def main():
    ap = argparse.ArgumentParser(description="對答案（Mac、Windows、Linux 都一樣）")
    ap.add_argument("app", help="story/a1-7、corpses/a1-7 …")
    ap.add_argument("--workers", type=int, help="有 worker.py：開幾個 worker")
    ap.add_argument("--cameras", nargs="+", default=["cam-99"], help="幾台假攝影機一起送")
    ap.add_argument("--onnx", action="store_true", help="2-6 以後：解答是 ONNX 的 24／16／8")
    ap.add_argument("--race", type=int, help="2-1、2-2：幾台一起送，量會不會卡")
    ap.add_argument("--webcam", type=int, help="路線 A：用筆電鏡頭拍幾秒")
    ap.add_argument("--fake", action="store_true", help="沒有鏡頭：用 helmet.mp4 假裝鏡頭（老師驗收用）")
    ap.add_argument("--fresh", action="store_true", help="從頭來：沒有判斷器 → fit → 再跑一次")
    ap.add_argument("--lines", action="store_true", help="3-7：安全帽線＋瑕疵線一起送")
    ap.add_argument("--care", action="store_true", help="4-7：照護線，沒判斷器 → fit → 有判斷器")
    ap.add_argument("--db", default=None, help="5-1：平台用的 DB_URL（不寫＝SQLite）")
    ap.add_argument("--writers", action="store_true", help="5-1：8 個 worker 同時寫平台")
    ap.add_argument("--prod", action="store_true", help="5-7：上線版全部串起來")
    ap.add_argument("--homework", action="store_true", help="Homework：看板的 label 重練判斷器")
    ap.add_argument("--platform-only", action="store_true", help="5-2、5-5：只開平台，跑這支程式")
    ap.add_argument("--server", default=None, help="5-4：只開這個資料夾的 server，跑這支程式")
    a = ap.parse_args()
    app = a.app.rstrip("/\\")
    expect = ANSWER_ONNX if a.onnx else ANSWER_PT
    if a.homework:
        ok = homework(app)
    elif a.platform_only:
        ok = with_platform(app)
    elif a.server:
        ok = with_server(app, a.server)
    elif a.prod:
        ok = prod(app)
    elif a.writers:
        ok = writers(app, a.db)
    elif a.care:
        ok = care(app)
    elif a.lines:
        ok = lines(app)
    elif a.race:
        ok = race(app, a.race)
    elif a.webcam:
        ok = webcam(app, a.webcam, a.fake)
    elif a.fresh:
        ok = fresh(app)
    elif a.workers:
        ok = with_workers(app, a.workers, a.cameras, expect)
    else:
        ok = basic(app, a.cameras, expect)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
