#!/usr/bin/env bash
# 教師驗收：Action 1-7 從頭跑一次（不用開三個終端機）。
#   bash tests/run_a1_7.sh                 跑解答 story/a1-7
#   bash tests/run_a1_7.sh corpses/a1-7    跑屍體
# 流程：清資料 → 開平台、server → fake_cam（沒有判斷器）→ fit 判斷器 → 清事件 → fake_cam 再一次
set -u
cd "$(dirname "$0")/.." || exit 1
APP=${1:-story/a1-7}
PY=${PY:-python}
OUT=story/my/test-$(basename "$APP")
mkdir -p "$OUT"
rm -f story/my/platform/events.db story/my/platform/judge.joblib

start() {
  $PY -m uvicorn --app-dir platform platform_db:app --port 8001 > "$OUT/platform.log" 2>&1 &
  P1=$!
  $PY -m uvicorn --app-dir "$APP" main:app --port 8000 > "$OUT/server.log" 2>&1 &
  P2=$!
  for i in $(seq 1 120); do
    curl -s localhost:8000/health > /dev/null && curl -s localhost:8001/summary > /dev/null && return
    sleep 1
  done
  echo "server 沒有起來，看 $OUT/server.log"
}
stop() { kill $P1 $P2 2>/dev/null; wait $P1 $P2 2>/dev/null; }

start
echo "== 第一輪：平台沒有判斷器（只看信心值 0.8／0.5）"
$PY fake_cam.py > "$OUT/cam1.log"
tail -1 "$OUT/cam1.log"
curl -s localhost:8001/summary; echo
stop

echo "== fit 判斷器"
$PY platform/fit_judge.py
rm -f story/my/platform/events.db

start
echo "== 第二輪：平台改用判斷器"
$PY fake_cam.py > "$OUT/cam2.log"
curl -s localhost:8001/summary; echo
stop
echo "== server 印出來的（第二輪）"
grep "秒，持續" "$OUT/server.log"
