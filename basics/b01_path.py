"""basics 01：程式怎麼找到 tools/？（每一格最上面那兩行）

    sys.path.append(str(Path(__file__).resolve().parents[2]))

執行（在 repo 根目錄）：
    python basics/b01_path.py
"""
import sys
from pathlib import Path

here = Path(__file__)
print("1. __file__（這支程式自己）：", here)
print("2. resolve()（變成完整路徑）：", here.resolve())
print("3. parents[0]（所在資料夾）：", here.resolve().parents[0])
print("4. parents[1]（再往上一層＝repo 根目錄）：", here.resolve().parents[1])

root = here.resolve().parents[1]
print("5. repo 根目錄裡有 tools/ 嗎？", (root / "tools").exists())

sys.path.append(str(root))         # 告訴 Python：import 的時候也去這裡找
from tools.paths import VIDEO      # 找得到了
print("6. tools.paths.VIDEO：", VIDEO.name)

# story/a1-4/main.py 在 story/a1-4/ 裡面，比這支深一層 → 用 parents[2]
