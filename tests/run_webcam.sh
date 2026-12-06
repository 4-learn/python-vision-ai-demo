#!/usr/bin/env bash
# 路線 A（筆電鏡頭）走一次 Action 1-7：平台＋server＋webcam_cam.py 拍 N 秒。
#   bash tests/run_webcam.sh 15            用真的鏡頭 0
#   FAKE=1 bash tests/run_webcam.sh 15     沒有鏡頭：用 helmet.mp4 假裝鏡頭（老師驗收用）
# 真的鏡頭沒有標準答案：看平台有沒有收到事件，再自己試「拿下帽子 1 秒以上」會不會 open。
set -u
cd "$(dirname "$0")/.." || exit 1
source tests/_common.sh
SEC=${1:-15}
APP=story/a1-7
OUT=story/my/test-webcam
mkdir -p "$OUT" story/my/platform
rm -f story/my/platform/events.db
cp tests/fixtures/judge-a1-7.joblib story/my/platform/judge.joblib
start_all "$APP" "$OUT"
# 暖機：先送一張，第一次推論比較慢（不算進結果）
$PY -c "from tools import cam; from tools.paths import VIDEO; import config; sec, jpg = next(cam.read_video(VIDEO)); print('暖機', cam.send_photo(config.SERVER + '/upload', 'warmup', 0, jpg, timeout=120))"
if [ "${FAKE:-0}" = "1" ]; then
  $PY tests/fake_webcam.py webcam_cam.py cam-web 0 "$SEC" > "$OUT/cam.log" 2>&1
else
  $PY webcam_cam.py cam-web 0 "$SEC" > "$OUT/cam.log" 2>&1
fi
SUMMARY=$(curl -s localhost:$PP/summary)
stop_all
echo "== webcam_cam.py 拍 $SEC 秒"
tail -1 "$OUT/cam.log"
awk '{print $NF}' "$OUT/cam.log" | grep -v 張 | sort | uniq -c
echo "== server 印出來的（前 8 行）"
grep "秒，持續" "$OUT/server.log" | head -8
echo "== 平台：$SUMMARY"
