# Action 5-1：平台改用 PostgreSQL（Mac／Linux；Windows 見簡報）
# 1. 開 PostgreSQL（一次就好）：
#    docker run -d --name vision-db --restart unless-stopped -p 5433:5432 -e POSTGRES_USER=vision -e POSTGRES_PASSWORD=vision -e POSTGRES_DB=vision postgres:16
# 2. 開平台：只多設一個環境變數 DB_URL，程式一行都不用改
DATABASE_URL=postgresql://vision:vision@localhost:5433/vision python -m uvicorn --app-dir platform platform_db:app --port 8001 --workers 4
