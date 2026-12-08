"""教師驗收：所有解答、屍體跑一次，最後印一張總表（Mac、Windows、Linux 都一樣）。

    python tests/run_all.py            Action 1、2 全部（Action 2 要 RabbitMQ）
    python tests/run_all.py 1          只跑 Action 1
    python tests/run_all.py 2          只跑 Action 2
    python tests/run_all.py b          只跑 basics/（新工具的最小範例）
    python tests/run_all.py 5          只跑 Action 5（要 RabbitMQ、PostgreSQL）
    python tests/run_all.py 4          只跑 Action 4（要 RabbitMQ）
    python tests/run_all.py 3          只跑 Action 3（要 RabbitMQ；第一次會下載瑕疵資料集）

完整輸出存在 story/my/run_all-report.txt。
每一項都有「預期」：解答要 ✓，屍體要 ✗（而且是那個症狀）。
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
REPORT = ROOT / "story" / "my" / "run_all-report.txt"

# (名稱, 指令, 預期)  預期："pass" 要 ✓、"fail" 要 ✗、"run" 只要跑得完、或輸出裡要有的一段字
A1 = [
    ("1-1 C 影片", ["video/a1_1_info.py"], "共 323 格"),
    ("1-1 C 屍體", ["corpses/a1-1-video/a1_1_info.py"], "打不開"),
    ("1-2 C 影片", ["video/a1_2_photo.py"], "第 3 秒"),
    ("1-2 C 屍體", ["corpses/a1-2-video/a1_2_photo.py"], "拿不到"),
    ("1-3 C 影片", ["video/a1_3_every.py"], "留下 108 張"),
    ("1-3 C 屍體", ["corpses/a1-3-video/a1_3_every.py"], "讀了 1 格"),
    ("1-1 A 鏡頭（假）", ["tests/fake_webcam.py", "webcam/a1_1_find.py"], "找到 1 個鏡頭"),
    ("1-1 A 屍體（假）", ["tests/fake_webcam.py", "corpses/a1-1-webcam/a1_1_find.py"], "找到 0 個鏡頭"),
    ("1-2 A 鏡頭（假）", ["tests/fake_webcam.py", "webcam/a1_2_photo.py"], "拍好了"),
    ("1-2 A 屍體（假）", ["tests/fake_webcam.py", "corpses/a1-2-webcam/a1_2_photo.py"], "could not find a writer"),
    ("1-3 A 鏡頭（假）", ["tests/fake_webcam.py", "webcam/a1_3_rate.py"], "留下 10 張"),
    ("1-3 A 屍體（假）", ["tests/fake_webcam.py", "corpses/a1-3-webcam/a1_3_rate.py"], "留下 0 張"),
    ("1-7 解答（從頭）", ["tests/check.py", "story/a1-7", "--fresh"], "pass"),
    ("1-7 屍體", ["tests/check.py", "corpses/a1-7"], "fail"),
    ("1-7 extra/1", ["tests/check.py", "corpses/a1-7-extra/1"], "模型載入了"),
    ("1-7 extra/2", ["tests/check.py", "corpses/a1-7-extra/2"], "fail"),
    ("1-7 extra/4", ["tests/check.py", "corpses/a1-7-extra/4"], "fail"),
    ("1-7 extra/5", ["tests/check.py", "corpses/a1-7-extra/5"], "fail"),
    ("路線 A 到 1-7（假）", ["tests/check.py", "story/a1-7", "--webcam", "20", "--fake"], "run"),
]
TWO = ["--cameras", "cam-01", "cam-04"]
A2 = [
    ("2-1 量測", ["tests/check.py", "story/a2-1", "--race", "4"], "run"),
    ("2-2 解答", ["story/a2-2/mq_ping.py"], "✓ 連上了"),
    ("2-2 屍體", ["corpses/a2-2/mq_ping.py"], "✗ 連不上"),
    ("2-3 解答", ["story/a2-3/mq_hello.py"], "拿到 5 個"),
    ("2-3 屍體", ["corpses/a2-3/mq_hello.py"], "拿到 0 個"),
    ("2-4 解答", ["tests/check.py", "story/a2-4", "--workers", "1"], "pass"),
    ("2-4 屍體", ["tests/check.py", "corpses/a2-4", "--workers", "1"], "1 張拿走了沒 ack"),
    ("2-5 解答", ["tests/check.py", "story/a2-5", "--workers", "2"] + TWO, "pass"),
    ("2-5 屍體", ["tests/check.py", "corpses/a2-5", "--workers", "2"] + TWO, "fail"),
    ("2-6 屍體（320）", ["corpses/a2-6/export_onnx.py"], "run"),
    ("2-6 屍體比較", ["corpses/a2-6/compare.py"], "張有 head"),
    ("2-6 解答（640）", ["story/a2-6/export_onnx.py"], "run"),
    ("2-6 解答比較", ["story/a2-6/compare.py"], "張有 head"),
    ("2-6 worker", ["tests/check.py", "story/a2-6", "--workers", "1", "--onnx"], "pass"),
    ("2-7 解答", ["tests/check.py", "story/a2-7", "--workers", "2", "--onnx"] + TWO, "pass"),
    ("2-7 屍體", ["tests/check.py", "corpses/a2-7", "--workers", "2", "--onnx"] + TWO, "fail"),
    ("2-7 extra/1", ["tests/check.py", "corpses/a2-7-extra/1", "--workers", "2", "--onnx"] + TWO, "還有 0 張在排隊"),
    ("2-7 extra/2", ["tests/check.py", "corpses/a2-7-extra/2", "--workers", "2", "--onnx"] + TWO, "2 張拿走了沒 ack"),
    ("2-7 extra/4", ["tests/check.py", "corpses/a2-7-extra/4", "--workers", "2", "--onnx"] + TWO, "做完 108 ／ 216 張"),
    ("2-7 extra/5", ["tests/check.py", "corpses/a2-7-extra/5", "--workers", "2", "--onnx"] + TWO, "fail"),
]


A3 = [
    ("3-1 解答", ["story/a3-1/look_photo.py"], "暗 → 亮"),
    ("3-1 屍體", ["corpses/a3-1/look_photo.py"], "NoneType"),
    ("3-2 示範", ["story/a3-2/fix_color.py"], "修法 2 校正   ： 14 / 54"),
    ("3-2 白卡", ["story/a3-2/white_card.py", "--demo", "purple"], "COLOR_GAIN = (0.92, 1.22, 0.92)"),
    ("3-2 解答 紫", ["story/a3-2/tune_color.py", "--light", "purple"], "建議：COLOR_FIX = \"gray_world\""),
    ("3-2 解答 黃", ["story/a3-2/tune_color.py", "--light", "yellow"], "建議：維持 COLOR_FIX = \"none\""),
    ("3-2 解答 示範影片", ["story/a3-2/tune_color.py", "--video", "data/video/helmet_purple.mp4"], "建議：COLOR_FIX = \"gray_world\"（2 → 9 張）"),
    ("3-2 屍體 黃", ["corpses/a3-2/tune_color.py", "--light", "yellow"], "建議：COLOR_FIX = \"gain\""),
    ("3-3 解答", ["story/a3-3/defect_v1.py"], "stain.jpg → NG ： 3 個瑕疵"),
    ("3-3 屍體", ["corpses/a3-3/defect_v1.py"], "ok.jpg → NG"),
    ("3-4 解答", ["story/a3-4/kernels.py"], "一樣嗎？ True"),
    ("3-4 屍體", ["corpses/a3-4/kernels.py"], "一樣嗎？ False"),
    ("3-5 解答", ["story/a3-5/cnn_okng.py"], "存好"),
    ("3-5 屍體", ["corpses/a3-5/cnn_okng.py"], "第 8 輪"),
    ("3-6 解答", ["story/a3-6/predict_defect.py"], "準確率 0.9"),
    ("3-6 屍體", ["corpses/a3-6/predict_defect.py"], "準確率 0.1"),
    ("3-7 解答", ["tests/check.py", "story/a3-7", "--lines"], "pass"),
    ("3-7 屍體", ["tests/check.py", "corpses/a3-7", "--lines"], "fail"),
    ("3-7 extra/1", ["tests/check.py", "corpses/a3-7-extra/1", "--lines"], "fail"),
    ("3-7 extra/2", ["tests/check.py", "corpses/a3-7-extra/2", "--lines"], "fail"),
    ("3-7 extra/3", ["tests/check.py", "corpses/a3-7-extra/3", "--lines"], "fail"),
    ("3-7 extra/4", ["tests/check.py", "corpses/a3-7-extra/4", "--lines"], "fail"),
]


A4 = [
    ("4-1 解答", ["story/a4-1/keypoints.py"], "頭比腳高 239"),
    ("4-1 屍體", ["corpses/a4-1/keypoints.py"], "頭比腳高 -239"),
    ("4-2 解答", ["story/a4-2/posture.py"], " 6.0 秒 寬高 0.6 角度 64   "),
    ("4-2 屍體", ["corpses/a4-2/posture.py"], "角度 85 倒下"),
    ("4-3 解答", ["story/a4-3/track_people.py"], "跳很遠 0 次"),
    ("4-3 屍體", ["corpses/a4-3/track_people.py"], "跳很遠 8 次"),
    ("4-4 解答", ["story/a4-4/track_gap.py"], "共 2 個人"),
    ("4-4 屍體", ["corpses/a4-4/track_gap.py"], "共 4 個人"),
    ("4-5 解答", ["story/a4-5/lying_timer.py"], "fall → 報警 1 次"),
    ("4-5 屍體", ["corpses/a4-5/lying_timer.py"], "fall → 報警 0 次"),
    ("4-6 解答", ["story/a4-6/evidence.py"], "alarm.jpg ：檔案裡的臉清晰度 10"),
    ("4-6 屍體", ["corpses/a4-6/evidence.py"], "alarm.jpg ：檔案裡的臉清晰度 11"),
    ("4-7 解答", ["tests/check.py", "story/a4-7", "--care"], "pass"),
    ("4-7 屍體", ["tests/check.py", "corpses/a4-7", "--care"], "fail"),
    ("4-7 extra/1", ["tests/check.py", "corpses/a4-7-extra/1", "--care"], "fail"),
    ("4-7 extra/2", ["tests/check.py", "corpses/a4-7-extra/2", "--care"], "fail"),
    ("4-7 extra/3", ["tests/check.py", "corpses/a4-7-extra/3", "--care"], "fail"),
    ("4-7 extra/4", ["tests/check.py", "corpses/a4-7-extra/4", "--care"], "做完 0 ／ 50 張"),
]


PG = "postgresql://vision:vision@localhost:5433/vision"
A5 = [
    ("5-1 解答", ["tests/check.py", "story/a5-1/many_writers.py", "--writers", "--db", "story/a5-1/start_platform.sh"], "pass"),
    ("5-1 屍體", ["tests/check.py", "corpses/a5-1/many_writers.py", "--writers", "--db", "corpses/a5-1/start_platform.sh"], "fail"),
    ("5-2 解答", ["tests/check.py", "story/a5-2/watch_cameras.py", "--platform-only"], "離線的攝影機： ['cam-02']"),
    ("5-2 屍體", ["tests/check.py", "corpses/a5-2/watch_cameras.py", "--platform-only"], "離線的攝影機： []"),
    ("5-3 解答", ["story/a5-3/dead_letter.py"], "photos.dead 有 1 張；photos.care 還剩 0 張"),
    ("5-3 屍體", ["corpses/a5-3/dead_letter.py"], "photos.dead 有 0 張"),
    ("5-4 解答", ["tests/check.py", "story/a5-4/attack.py", "--server", "story/a5-4"], "結果： 200 401 401 413 415 400 429"),
    ("5-4 屍體", ["tests/check.py", "corpses/a5-4/attack.py", "--server", "corpses/a5-4"], "結果： 200 401 200 413 415 400 429"),
    ("5-5 解答", ["tests/check.py", "story/a5-5/check_dashboard.py", "--platform-only"], "PATCH 2 false_alarm → 200"),
    ("5-5 屍體", ["tests/check.py", "corpses/a5-5/check_dashboard.py", "--platform-only"], "false-alarm → 400"),
    ("5-6 解答", ["story/a5-6/handover.py"], "3 / 3 個模型的指紋對得上"),
    ("5-6 屍體", ["corpses/a5-6/handover.py"], "0 / 3 個模型的指紋對得上"),
    ("5-7 解答", ["tests/check.py", "story/a5-7", "--prod"], "pass"),
    ("5-7 屍體", ["tests/check.py", "corpses/a5-7", "--prod"], "fail"),
    ("5-7 extra/1", ["tests/check.py", "corpses/a5-7-extra/1", "--prod"], "fail"),
    ("5-7 extra/2", ["tests/check.py", "corpses/a5-7-extra/2", "--prod"], "fail"),
    ("5-7 extra/3", ["tests/check.py", "corpses/a5-7-extra/3", "--prod"], "fail"),
    ("5-7 extra/4", ["tests/check.py", "corpses/a5-7-extra/4", "--prod"], "fail"),
    ("Homework 解答", ["tests/check.py", "story/homework", "--homework"], "pass"),
    ("Homework 屍體", ["tests/check.py", "corpses/homework", "--homework"], "fail"),
]


BASICS = [
    ("b01 path", ["basics/b01_path.py"], "tools.paths.VIDEO： helmet.mp4"),
    ("b02 影片", ["basics/b02_opencv_video.py"], "讀了 323 格"),
    ("b04 threading", ["basics/b04_threading.py"], "三台一起： 1.0 秒"),
    ("b06 async", ["basics/b06_async.py"], "丟到別的 thread 等： 1.0 秒"),
    ("b07 numpy", ["basics/b07_numpy.py"], "250 + 10 = [4]"),
    ("b08 照片", ["basics/b08_opencv_image.py"], "和 imread 一樣嗎？ True"),
    ("b09 輪廓", ["basics/b09_opencv_tools.py"], "面積 ≥ 200 的： 1 個"),
    ("b10 卷積", ["basics/b10_conv_pictures.py"], "filter2D 算的 = 46.0"),
    ("b11 torch", ["basics/b11_torch.py"], "x = 20 → 41.0"),
    ("b12 CNN", ["basics/b12_cnn_layers.py"], "(576, 7, 7)"),
    ("b13 pose", ["basics/b13_pose.py"], "(1, 17, 2)"),
    ("b14 角度", ["basics/b14_angle.py"], "躺平   肩 (100, 100) 髖 (200, 105)： 87 度"),
    ("b15 track", ["basics/b15_track.py"], "第 5 秒 track：id [1, 2]"),
    ("b16 yaml", ["basics/b16_yaml.py"], "track_buffer = 30"),
    ("b17 狀態", ["basics/b17_state.py"], "4 秒 id 1 倒著，已經 3 秒"),
    ("b18 模糊", ["basics/b18_blur.py"], "模糊 51 × 51 清晰度 1.8"),
    ("b19 環境變數", ["basics/b19_env.py"], "沒設 DB_URL"),
    ("b20 資料庫", ["basics/b20_sqlalchemy_url.py"], "postgresql → [(1, 'cam-01'), (2, 'cam-02')]"),
    ("b21 狀態碼", ["basics/b21_status_codes.py"], "正常     → 200"),
    ("b23 指紋", ["basics/b23_sha256.py"], "573f36ded754dfb2"),
]


def run(name, args, expect, report):
    t0 = time.time()
    r = subprocess.run([PY] + args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    out = r.stdout + r.stderr
    report.write("\n######## " + name + "：python " + " ".join(args) + "\n" + out)
    if expect == "pass":
        ok = "✓ 修好了" in out
    elif expect == "fail":
        ok = "✗ 還沒修好" in out
    elif expect == "run":
        ok = r.returncode == 0
    else:
        ok = expect in out
    last = ""
    for line in out.splitlines():
        if line.startswith("✓") or line.startswith("✗") or expect in line:
            last = line.strip()
    mark = "OK " if ok else "!! "
    print(mark + name.ljust(18) + str(round(time.time() - t0)).rjust(4) + " 秒  " + last[:70], flush=True)
    return ok


def main():
    which = sys.argv[1:] or ["1", "2"]
    items = []
    if "1" in which:
        items = items + A1
    if "2" in which:
        items = items + A2
    if "3" in which:
        items = items + A3
    if "4" in which:
        items = items + A4
    if "5" in which:
        items = items + A5
    if "b" in which:
        items = items + BASICS
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    bad = 0
    with open(REPORT, "w", encoding="utf-8") as report:
        for name, args, expect in items:
            if not run(name, args, expect, report):
                bad = bad + 1
    print()
    print("全部", len(items), "項，", "沒問題" if bad == 0 else str(bad) + " 項和預期不同（!! 那幾行）")
    print("完整輸出：", REPORT)
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()
