#!/usr/bin/env bash
# 跑一輪：平台用解答的判斷器（tests/fixtures/judge-a1-7.joblib），server 用指定的資料夾
#   bash tests/run_one.sh corpses/a1-7
# port 在 config.py（預設 8000、8001）；被佔走就改 config.py。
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
$PY -c "from tools import cam; from tools.paths import VIDEO; sec, jpg = next(cam.read_video(VIDEO)); print('暖機', import config; cam.send_photo(config.SERVER + '/upload', 'warmup', 0, jpg, timeout=120))"
START=$(date +%s)
$PY fake_cam.py > "$OUT/cam.log"
echo "== fake_cam（$(( $(date +%s) - START )) 秒）"
awk '{print $NF}' "$OUT/cam.log" | grep -v 張 | sort | uniq -c
SUMMARY=$(curl -s localhost:$PP/summary)
stop_all
echo "== server.log（重點）"
grep -c "載入模型" "$OUT/server.log" | sed 's/^/載入模型次數：/'
grep -E "秒，持續|Error|HTTP/1.1\" (404|422|500)" "$OUT/server.log" | head -12
echo "== 對答案"
echo "你的：  $SUMMARY"
echo "解答：  {\"events\":25,\"alert_status\":{\"pending_review\":9,\"open\":16}}"
LOADS=$(grep -c "載入模型" "$OUT/server.log")
$PY - "$SUMMARY" "$LOADS" <<'PYEOF'
import json, sys
try:
    got = json.loads(sys.argv[1])
except ValueError:
    got = {}
loads = int(sys.argv[2])
count = got.get("alert_status", {})
same = got.get("events") == 25 and count.get("open") == 16 and count.get("pending_review") == 9
if same and loads == 1:
    print("✓ 修好了：數字和解答一樣，模型只載入 1 次")
elif same:
    print("✗ 還沒修好：數字和解答一樣，但模型載入了", loads, "次（應該只有 1 次）：每張都在重新載模型")
else:
    print("✗ 還沒修好：數字和解答不一樣（看上面的持續秒數、open 幾次）")
PYEOF
