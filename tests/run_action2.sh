#!/usr/bin/env bash
# Action 2 全部跑一次（教師驗收）：每一格的解答、屍體，最後印一張總表。
#   bash tests/run_action2.sh
# RabbitMQ 要先開：docker run -d --name vision-mq -p 5672:5672 -p 15672:15672 rabbitmq:4-management
set -u
cd "$(dirname "$0")/.." || exit 1
PY=${PY:-python}
LOG=story/my/action2-report.txt
mkdir -p story/my
: > "$LOG"
say() { echo "$*" | tee -a "$LOG"; }

say "######## 2-1、2-2：4 台一起送（race.py）"
for a in story/a2-1 story/a2-2 corpses/a2-2; do
  bash tests/run_race.sh "$a" 4 2>&1 | grep -v 暖機 | tee -a "$LOG"
done

say "######## 2-3：mq_hello"
for a in story/a2-3 corpses/a2-3; do
  say "== $a"; $PY "$a/mq_hello.py" 2>&1 | tail -1 | tee -a "$LOG"
done

say "######## 2-4：1 個 worker"
bash tests/run_mq.sh story/a2-4 1 2>&1 | tail -7 | tee -a "$LOG"
say "== corpses/a2-4（忘了 ack）"
bash tests/run_mq.sh corpses/a2-4 1 2>&1 | tail -8 | tee -a "$LOG"

say "######## 2-5：2 台攝影機、2 個 worker"
CAMERAS="cam-01 cam-04" bash tests/run_mq.sh story/a2-5 2 2>&1 | tail -8 | tee -a "$LOG"
say "== corpses/a2-5（用秒數分 queue）"
CAMERAS="cam-01 cam-04" bash tests/run_mq.sh corpses/a2-5 2 2>&1 | tail -8 | tee -a "$LOG"

say "######## 2-6：ONNX"
for a in story/a2-6 corpses/a2-6; do
  say "== $a"
  rm -f models/helmet-best.onnx
  $PY "$a/export_onnx.py" > /dev/null 2>&1
  $PY "$a/compare.py" 2>&1 | grep -v "載入模型\|Loading\|Using ONNX" | tee -a "$LOG"
done
rm -f models/helmet-best.onnx
$PY story/a2-6/export_onnx.py > /dev/null 2>&1
EXPECT="24 16 8" bash tests/run_mq.sh story/a2-6 1 2>&1 | tail -7 | tee -a "$LOG"

say "######## 2-7：綜合（2 台、2 個 worker、ONNX）"
CAMERAS="cam-01 cam-04" EXPECT="24 16 8" bash tests/run_mq.sh story/a2-7 2 2>&1 | tail -8 | tee -a "$LOG"
for c in corpses/a2-7 corpses/a2-7-extra/1 corpses/a2-7-extra/2 corpses/a2-7-extra/4 corpses/a2-7-extra/5; do
  say "== $c"
  CAMERAS="cam-01 cam-04" EXPECT="24 16 8" bash tests/run_mq.sh "$c" 2 2>&1 | tail -9 | tee -a "$LOG"
done
say "完整紀錄：$LOG"
