#!/usr/bin/env bash
# 教師驗收：Action 1-7 從頭跑一次（不用開三個終端機）。
#   bash tests/run_a1_7.sh                 跑解答 story/a1-7
#   bash tests/run_a1_7.sh corpses/a1-7    跑屍體
# 流程：清資料 → 開平台、server → fake_cam（沒有判斷器）→ fit 判斷器 → 清事件 → fake_cam 再一次
# port 在 config.py（預設 8000、8001）；被佔走就改 config.py。
set -u
cd "$(dirname "$0")/.." || exit 1
source tests/_common.sh
APP=${1:-story/a1-7}
OUT=story/my/test-$(echo "$APP" | tr '/' '_')
mkdir -p "$OUT" story/my/platform
rm -f story/my/platform/events.db story/my/platform/judge.joblib

start_all "$APP" "$OUT"
echo "== 第一輪：平台沒有判斷器（只看信心值 0.8／0.5）"
$PY fake_cam.py > "$OUT/cam1.log"
tail -1 "$OUT/cam1.log"
curl -s localhost:$PP/summary; echo
stop_all

echo "== fit 判斷器"
$PY platform/fit_judge.py || exit 1
rm -f story/my/platform/events.db

start_all "$APP" "$OUT"
echo "== 第二輪：平台改用判斷器"
$PY fake_cam.py > "$OUT/cam2.log"
curl -s localhost:$PP/summary; echo
stop_all
echo "== server 印出來的（第二輪）"
grep "秒，持續" "$OUT/server.log"
