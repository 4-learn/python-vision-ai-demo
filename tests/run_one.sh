#!/usr/bin/env bash
# 跑一輪：平台用解答的判斷器（tests/fixtures/judge-a1-7.joblib），server 用指定的資料夾
#   bash tests/run_one.sh corpses/a1-7
# 8000、8001 要空著：上一門課的平台（也是 8000）要先關掉。
set -u
cd "$(dirname "$0")/.." || exit 1
source tests/_common.sh
APP=${1:?用法：bash tests/run_one.sh corpses/a1-7}
OUT=story/my/test-$(echo "$APP" | tr '/' '_')
mkdir -p "$OUT" story/my/platform
rm -f story/my/platform/events.db
cp tests/fixtures/judge-a1-7.joblib story/my/platform/judge.joblib

start_all "$APP" "$OUT"
# 暖機：先送一張，第一次推論比較慢（不算進結果）
$PY -c "from tools import cam; from tools.paths import VIDEO; sec, jpg = next(cam.read_video(VIDEO)); print('暖機', cam.send_photo('http://localhost:8000/upload', 'warmup', 0, jpg, timeout=120))"
START=$(date +%s)
$PY fake_cam.py > "$OUT/cam.log"
echo "== fake_cam（$(( $(date +%s) - START )) 秒）"
awk '{print $NF}' "$OUT/cam.log" | grep -v 張 | sort | uniq -c
SUMMARY=$(curl -s localhost:8001/summary)
stop_all
echo "== server.log（重點）"
grep -c "載入模型" "$OUT/server.log" | sed 's/^/載入模型次數：/'
grep -E "秒，持續|Error|HTTP/1.1\" (404|422|500)" "$OUT/server.log" | head -12
echo "== 對答案"
echo "你的：  $SUMMARY"
echo "解答：  {\"events\":25,\"alert_status\":{\"pending_review\":9,\"open\":16}}"
$PY - "$SUMMARY" <<'PYEOF'
import json, sys
try:
    got = json.loads(sys.argv[1])
except ValueError:
    got = {}
ok = got.get("events") == 25 and got.get("alert_status", {}).get("open") == 16 \
    and got.get("alert_status", {}).get("pending_review") == 9
print("✓ 和解答一樣：修好了" if ok else "✗ 和解答不一樣：還沒修好（看上面的持續秒數、open 幾次）")
PYEOF
LOADS=$(grep -c "載入模型" "$OUT/server.log")
if [ "$LOADS" -gt 1 ]; then
  echo "✗ 但是模型載入了 $LOADS 次（應該只有 1 次）：結果對，每張都在重新載模型，所以很慢"
fi
