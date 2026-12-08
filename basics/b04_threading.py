"""basics 04：threading：同時做好幾件事（race.py 讓 8 台攝影機一起送，就是這樣）

    t = threading.Thread(target=函式, args=(參數,))
    t.start()     開始（不會等它做完，馬上往下走）
    t.join()      等它做完
執行（在 repo 根目錄）：
    python basics/b04_threading.py
"""
import threading
import time


def camera(name):
    """假裝一台攝影機：送一張要 1 秒。"""
    time.sleep(1)
    print("  ", name, "送完了")


# 1. 一台一台來
start = time.time()
for name in ("cam-1", "cam-2", "cam-3"):
    camera(name)
print("一台一台：", round(time.time() - start, 1), "秒")

# 2. 三台一起
start = time.time()
threads = []
for name in ("cam-1", "cam-2", "cam-3"):
    t = threading.Thread(target=camera, args=(name,))
    t.start()
    threads.append(t)
for t in threads:
    t.join()
print("三台一起：", round(time.time() - start, 1), "秒")
