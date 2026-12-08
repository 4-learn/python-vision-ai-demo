"""basics 06：async、await：等的時候，讓別人先做（2-4 的 server 改成 async def）

    async def 函式():       這個函式可以「暫停」
        await 某件要等的事   等的時候，把位子讓給別人
執行（在 repo 根目錄）：
    python basics/b06_async.py
"""
import asyncio
import time


async def good_cashier(name):
    """會讓位的櫃檯：await asyncio.sleep，等的時候別人可以先做。"""
    await asyncio.sleep(1)
    print("  ", name, "好了")


async def bad_cashier(name):
    """不會讓位的櫃檯：time.sleep 會把整個程式卡住。"""
    time.sleep(1)
    print("  ", name, "好了")


async def main():
    start = time.time()
    await asyncio.gather(good_cashier("A"), good_cashier("B"), good_cashier("C"))
    print("await asyncio.sleep：", round(time.time() - start, 1), "秒")

    start = time.time()
    await asyncio.gather(bad_cashier("A"), bad_cashier("B"), bad_cashier("C"))
    print("time.sleep（卡住）：", round(time.time() - start, 1), "秒")

    start = time.time()
    await asyncio.gather(*[asyncio.to_thread(time.sleep, 1) for _ in range(3)])
    print("丟到別的 thread 等：", round(time.time() - start, 1), "秒   ← run_in_threadpool 就是這招")


asyncio.run(main())
