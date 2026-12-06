#!/usr/bin/env bash
# Action 2-4 以後：平台＋server（只放 queue）＋N 個 worker，fake_cam 送完後等 queue 清空，對答案。
#   bash tests/run_mq.sh story/a2-4 2          # 2 個 worker
#   CAMERAS="cam-01 cam-04" bash tests/run_mq.sh story/a2-4 2    # 2 台攝影機一起送
# RabbitMQ 要先開：docker run -d --name vision-mq -p 5672:5672 -p 15672:15672 rabbitmq:4-management
set -u
cd "$(dirname "$0")/.." || exit 1
source tests/_common.sh
APP=${1:?用法：bash tests/run_mq.sh story/a2-4 [worker 數]}
N=${2:-1}
export WORKERS=$N            # server 和 worker 都照這個數字分 queue
CAMERAS=${CAMERAS:-cam-99}
# 每台攝影機的解答：.pt 是 25 16 9；ONNX（2-6 以後）是 24 16 8
EXPECT=${EXPECT:-"25 16 9"}
OUT=story/my/test-$(echo "$APP" | tr '/' '_')
mkdir -p "$OUT" story/my/platform
rm -f story/my/platform/events.db "$OUT"/worker*.log
cp tests/fixtures/judge-a1-7.joblib story/my/platform/judge.joblib
$PY -c "from tools import mq; mq.purge()" || { echo "✗ 連不上 RabbitMQ：先 docker run（看 README）"; exit 1; }

start_all "$APP" "$OUT"
WPIDS=""
for i in $(seq 0 $((N - 1))); do
  $PY "$APP/worker.py" "$i" > "$OUT/worker$i.log" 2>&1 &
  WPIDS="$WPIDS $!"
done
trap 'kill $P1 $P2 $WPIDS 2>/dev/null' EXIT
for i in $(seq 1 60); do [ "$(grep -l "等 photos" "$OUT"/worker*.log 2>/dev/null | wc -l)" -ge "$N" ] && break; sleep 1; done

START=$(date +%s)
CPIDS=""
for c in $CAMERAS; do $PY fake_cam.py "$c" > "$OUT/cam-$c.log" 2>&1 & CPIDS="$CPIDS $!"; done
wait $CPIDS
SENT=$(( $(date +%s) - START ))
# 等 queue 清空（ready 和處理中都是 0）
for i in $(seq 1 600); do
  LEFT=$($PY -c "from tools import mq; print(sum(mq.counts().values()))")
  BUSY=$(curl -s -u guest:guest "localhost:15672/api/queues" | $PY -c "import json,sys; print(sum(q.get('messages_unacknowledged',0) for q in json.load(sys.stdin)))")
  [ "$LEFT" = "0" ] && [ "$BUSY" = "0" ] && break
  # 30 秒都沒變少：沒有 worker 在拿（queue 名稱不對、worker 掛了）
  if [ "$i" = "1" ] || [ "$LEFT$BUSY" != "$LAST" ]; then LAST="$LEFT$BUSY"; STILL=0; else STILL=$((STILL + 1)); fi
  if [ "$STILL" -ge 30 ]; then echo "✗ queue 卡住了：還有 $LEFT 張在排隊、$BUSY 張拿走了沒 ack，30 秒都沒變"; break; fi
  sleep 1
done
DONE=$(( $(date +%s) - START ))
SUMMARY=$(curl -s localhost:$PP/summary)
kill $WPIDS 2>/dev/null; wait $WPIDS 2>/dev/null
stop_all
trap - EXIT

echo "== ${APP}：$N 個 worker，攝影機：$CAMERAS"
echo "fake_cam 送完：$SENT 秒（server 只放 queue，所以很快）"
echo "queue 清空：  $DONE 秒（worker 全部做完）"
for i in $(seq 0 $((N - 1))); do echo "worker $i 處理了 $(grep -c "秒，持續" "$OUT/worker$i.log") 筆事件"; done
grep -h -E "Error|Traceback" "$OUT"/worker*.log | head -3
set -- $EXPECT
echo "== 對答案（每台攝影機都應該是 $1 筆：open $2、pending_review $3）"
echo "你的：  $SUMMARY"
$PY - "$SUMMARY" "$CAMERAS" $EXPECT <<'PYEOF'
import json, sys
got = json.loads(sys.argv[1]) if sys.argv[1].startswith("{") else {}
n = len(sys.argv[2].split())
events, opened, review = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
count = got.get("alert_status", {})
ok = got.get("events") == events * n and count.get("open") == opened * n and count.get("pending_review") == review * n
if ok:
    print("✓ 修好了：每台都是", events, "筆、open", opened, "、pending_review", review)
else:
    print("✗ 還沒修好：和解答不一樣")
PYEOF
