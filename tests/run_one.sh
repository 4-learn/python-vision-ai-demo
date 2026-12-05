#!/usr/bin/env bash
# 跑一輪：平台用解答的判斷器（tests/fixtures/judge-a1-7.joblib），server 用指定的資料夾
#   bash tests/run_one.sh corpses/a1-7
set -u
cd "$(dirname "$0")/.." || exit 1
APP=$1
PY=${PY:-python}
OUT=story/my/test-$(echo "$APP" | tr '/' '_')
mkdir -p "$OUT" story/my/platform
rm -f story/my/platform/events.db
cp tests/fixtures/judge-a1-7.joblib story/my/platform/judge.joblib
$PY -m uvicorn --app-dir platform platform_db:app --port 8001 > "$OUT/platform.log" 2>&1 & P1=$!
$PY -m uvicorn --app-dir "$APP" main:app --port 8000 > "$OUT/server.log" 2>&1 & P2=$!
for i in $(seq 1 120); do curl -s localhost:8000/health >/dev/null && curl -s localhost:8001/summary >/dev/null && break; sleep 1; done
# 暖機：先送一張，第一次推論比較慢（不算進結果）
$PY -c "from tools import cam; from tools.paths import VIDEO; sec, jpg = next(cam.read_video(VIDEO)); print('暖機', cam.send_photo('http://localhost:8000/upload','warmup',0,jpg,timeout=120))"
START=$(date +%s)
$PY fake_cam.py > "$OUT/cam.log"
echo "== fake_cam（$(( $(date +%s) - START )) 秒）"; sort "$OUT/cam.log" | awk '{print $NF}' | sort | uniq -c | head; tail -1 "$OUT/cam.log"
echo "== 平台 /summary"; curl -s localhost:8001/summary; echo
kill $P1 $P2 2>/dev/null; wait $P1 $P2 2>/dev/null
echo "== server.log（重點）"
grep -c "載入模型" "$OUT/server.log" | sed 's/^/載入模型次數：/'
grep -E "秒，持續|Error|404|405|500" "$OUT/server.log" | head -12
