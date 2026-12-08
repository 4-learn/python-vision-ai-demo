"""basics 17：每個人一份記錄：dict 的三個寫法（4-5 狀態機用）

    since[pid] = sec          記下來
    pid in since              有沒有記過
    since.pop(pid, None)      刪掉（沒有也不會出錯）
執行（在 repo 根目錄）：
    python basics/b17_state.py
"""
# 一張一張進來：(第幾秒, 人的 id, 倒著嗎)
seen = [(0, 1, False), (0, 2, False),
        (1, 1, True), (1, 2, False),
        (2, 1, True), (2, 2, True),
        (3, 1, True), (3, 2, False),
        (4, 1, True), (4, 2, False)]

since = {}
for sec, pid, down in seen:
    if not down:
        since.pop(pid, None)                  # 站起來：清掉
        print(sec, "秒 id", pid, "站著", "→ since =", since)
        continue
    if pid not in since:
        since[pid] = sec                      # 剛倒下：記開始的時間
    print(sec, "秒 id", pid, "倒著，已經", sec - since[pid], "秒 → since =", since)
print("id 1 一直倒著（3 秒）；id 2 只倒了一下就起來（不算）")
