"""basics 19：環境變數：不改程式，換設定（5-1 的 DB_URL、5-7 的 CAM_KEY）

    os.environ.get("名字", "沒設時用這個")
設定方式（同一行，只對這一次有效）：
    Mac／Linux：   DB_URL=postgresql://… python basics/b19_env.py
    Windows（PowerShell）：$env:DB_URL="postgresql://…"; python basics/b19_env.py
執行（在 repo 根目錄）：
    python basics/b19_env.py
    DB_URL=postgresql://vision:vision@localhost:5433/vision python basics/b19_env.py
"""
import os

url = os.environ.get("DB_URL", "sqlite:///story/my/platform/events.db")
print("DB_URL =", url)
if url.startswith("postgresql"):
    print("→ 用 PostgreSQL")
else:
    print("→ 沒設 DB_URL：用 SQLite 檔案")
print("打錯名字（例如 DATABASE_URL）不會報錯：程式只會默默用預設值")
