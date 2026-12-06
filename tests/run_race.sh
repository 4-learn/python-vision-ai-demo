#!/usr/bin/env bash
# Action 2-1、2-2：開平台＋指定的 server，跑 race.py（N 台一起送）
#   bash tests/run_race.sh story/a2-1 4
set -u
cd "$(dirname "$0")/.." || exit 1
source tests/_common.sh
APP=${1:?用法：bash tests/run_race.sh story/a2-1 [台數]}
N=${2:-4}
OUT=story/my/test-$(echo "$APP" | tr '/' '_')
mkdir -p "$OUT" story/my/platform
rm -f story/my/platform/events.db
cp tests/fixtures/judge-a1-7.joblib story/my/platform/judge.joblib
start_all "$APP" "$OUT"
$PY -c "from tools import cam; from tools.paths import VIDEO; import config; sec, jpg = next(cam.read_video(VIDEO)); print('暖機', cam.send_photo(config.SERVER + '/upload', 'warmup', 0, jpg, timeout=120))"
echo "== ${APP}，$N 台一起送"
$PY race.py "$N"
stop_all
