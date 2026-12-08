"""basics 20：SQLAlchemy 換資料庫只換網址（綜合 Workshop 2 學過 SQLAlchemy 的 SQLite 版）

    create_engine("sqlite:///檔案.db")
    create_engine("postgresql://帳號:密碼@主機:port/資料庫")
同一段程式，兩種資料庫都跑一次。
執行（在 repo 根目錄；PostgreSQL 要先開，看 5-1）：
    python basics/b20_sqlalchemy_url.py
"""
from sqlalchemy import create_engine, text

URLS = ["sqlite:///story/my/basics_test.db",
        "postgresql://vision:vision@localhost:5433/vision"]

for url in URLS:
    try:
        engine = create_engine(url)
        with engine.begin() as db:                                     # begin：做完自動 commit
            db.execute(text("DROP TABLE IF EXISTS basics_demo"))
            db.execute(text("CREATE TABLE basics_demo (id INTEGER, name VARCHAR(20))"))
            db.execute(text("INSERT INTO basics_demo VALUES (1, 'cam-01'), (2, 'cam-02')"))
            rows = db.execute(text("SELECT id, name FROM basics_demo")).fetchall()
        print(engine.url.get_backend_name().ljust(10), "→", [tuple(r) for r in rows])
    except Exception as e:
        print(url.split(":")[0].ljust(10), "→ 連不上：", type(e).__name__, "（PostgreSQL 有開嗎？）")
