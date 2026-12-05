# tests/ 共用：開關平台（8001）和 server（8000），確定起來的是自己的程式。
# 被 source 進來用，不要直接執行。

PY=${PY:-python}

port_free() {   # $1 port：被佔走就說是誰、回傳 1
  if $PY - "$1" <<'EOF'
import socket, sys
s = socket.socket()
try:
    s.bind(("127.0.0.1", int(sys.argv[1])))
except OSError:
    sys.exit(1)
EOF
  then return 0; fi
  echo "✗ port $1 已經有程式在用（常見：上一門課的 platform_db.py 還開著、或上次的 uvicorn 沒關）"
  if command -v lsof > /dev/null; then lsof -nP -iTCP:"$1" -sTCP:LISTEN | sed 's/^/    /'; fi
  echo "  先關掉它（那個終端機按 Ctrl+C，或 kill 上面的 PID），再跑一次"
  return 1
}

wait_ok() {     # $1 url、$2 名稱、$3 log：等到回 200，最多 120 秒
  for i in $(seq 1 120); do
    if [ "$(curl -s -o /dev/null -w '%{http_code}' "$1")" = "200" ]; then return 0; fi
    sleep 1
  done
  echo "✗ $2 沒有起來，看 $3："
  tail -5 "$3" | sed 's/^/    /'
  return 1
}

start_all() {   # $1 server 的資料夾、$2 log 資料夾
  port_free 8001 || exit 1
  port_free 8000 || exit 1
  $PY -m uvicorn --app-dir platform platform_db:app --port 8001 > "$2/platform.log" 2>&1 &
  P1=$!
  $PY -m uvicorn --app-dir "$1" main:app --port 8000 > "$2/server.log" 2>&1 &
  P2=$!
  trap 'kill $P1 $P2 2>/dev/null' EXIT
  wait_ok localhost:8001/summary "平台（8001）" "$2/platform.log" || exit 1
  wait_ok localhost:8000/health "server（8000）" "$2/server.log" || exit 1
}

stop_all() {
  kill $P1 $P2 2>/dev/null
  wait $P1 $P2 2>/dev/null
  trap - EXIT
}
