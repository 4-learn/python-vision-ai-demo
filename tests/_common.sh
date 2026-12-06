# tests/ 共用：開關平台和 server（port 讀 config.py），確定起來的是自己的程式。
# 被 source 進來用，不要直接執行。

PY=${PY:-python}
SP=$($PY -c "import config; print(config.SERVER_PORT)")
PP=$($PY -c "import config; print(config.PLATFORM_PORT)")

port_free() {   # $1 port：被佔走就說是誰、回傳 1（剛關掉的 server 可能還在收尾，等最多 10 秒）
  if $PY - "$1" <<'EOF'
import socket, sys, time
for i in range(20):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", int(sys.argv[1])))
        sys.exit(0)
    except OSError:
        s.close()
        time.sleep(0.5)
sys.exit(1)
EOF
  then return 0; fi
  echo "✗ port $1 已經有程式在用（常見：上一門課的 platform_db.py 還開著、或上次的 uvicorn 沒關）"
  echo "  不想關它：改 config.py 的 SERVER_PORT／PLATFORM_PORT，換一個沒人用的數字"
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
  port_free $PP || exit 1
  port_free $SP || exit 1
  $PY -m uvicorn --app-dir platform platform_db:app --port $PP > "$2/platform.log" 2>&1 &
  P1=$!
  $PY -m uvicorn --app-dir "$1" main:app --port $SP > "$2/server.log" 2>&1 &
  P2=$!
  trap 'kill $P1 $P2 2>/dev/null' EXIT
  wait_ok localhost:$PP/summary "平台（${PP}）" "$2/platform.log" || exit 1
  wait_ok localhost:$SP/health "server（${SP}）" "$2/server.log" || exit 1
}

stop_all() {
  kill $P1 $P2 2>/dev/null
  wait $P1 $P2 2>/dev/null
  trap - EXIT
}
