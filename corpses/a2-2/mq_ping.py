"""Action 2-2：RabbitMQ 開好了嗎？程式、網頁各連一次。

先開 RabbitMQ（一次就好，之後它會一直開著）：
    docker run -d --name vision-mq -p 5672:5672 -p 15672:15672 rabbitmq:4-management

執行（在 repo 根目錄）：
    python corpses/a2-2/mq_ping.py
"""
import warnings

import pika
import requests

warnings.filterwarnings("ignore", category=DeprecationWarning)   # pika 1.5 的提醒，不影響使用

HOST = "localhost"
PROGRAM_PORT = 15672     # 程式（server、worker）連這個
WEB_PORT = 15672         # 管理網頁：人用瀏覽器看這個

# 1. 程式連得到嗎？
print("1. 程式連 RabbitMQ（port", PROGRAM_PORT, "）")
try:
    conn = pika.BlockingConnection(pika.ConnectionParameters(host=HOST, port=PROGRAM_PORT,
                                                             connection_attempts=1, socket_timeout=3))
    print("   ✓ 連上了")
    conn.close()
except Exception as e:
    print("   ✗ 連不上：", type(e).__name__)
    print("     RabbitMQ 有開嗎？終端機打 docker ps 看看有沒有 vision-mq")

# 2. 管理網頁打得開嗎？
print("2. 管理網頁（port", WEB_PORT, "）")
try:
    r = requests.get("http://" + HOST + ":" + str(WEB_PORT) + "/api/overview",
                     auth=("guest", "guest"), timeout=3)
    print("   ✓ RabbitMQ", r.json()["rabbitmq_version"])
    print("   瀏覽器打開 http://localhost:" + str(WEB_PORT) + "（帳號、密碼都是 guest）")
except Exception as e:
    print("   ✗ 打不開：", type(e).__name__)
