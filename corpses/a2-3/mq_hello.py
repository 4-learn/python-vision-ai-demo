"""Action 2-3：第一次用 RabbitMQ：放 5 個、拿 5 個。

先開 RabbitMQ（一次就好，之後它會一直開著）：
    docker run -d --name vision-mq -p 5672:5672 -p 15672:15672 rabbitmq:4-management
    瀏覽器 http://localhost:15672（帳號、密碼都是 guest）

執行（在 repo 根目錄）：
    python corpses/a2-3/mq_hello.py
"""
import warnings

import pika

warnings.filterwarnings("ignore", category=DeprecationWarning)   # pika 1.5 的提醒，不影響使用

QUEUE = "hello"

conn = pika.BlockingConnection(pika.ConnectionParameters(host="localhost"))
channel = conn.channel()
channel.queue_declare(queue=QUEUE, durable=True)   # durable：RabbitMQ 重開 queue 還在；同一條 queue 大家都要寫一樣
channel.queue_declare(queue="Hello", durable=True)
channel.queue_purge(queue=QUEUE)                 # 先清空，每次跑結果都一樣

# 1. 放 5 個（publish）
for i in range(5):
    channel.basic_publish(exchange="", routing_key=QUEUE, body="照片 " + str(i))
    print("放進去：照片", i)

# 2. 拿 5 個（get）：一次拿一個，拿不到就是空的
got = 0
for i in range(5):
    method, properties, body = channel.basic_get(queue="Hello", auto_ack=True)
    if method is None:
        print("拿不到：queue 是空的")
    else:
        print("拿出來：", body.decode())
        got = got + 1

left = channel.queue_declare(queue=QUEUE, durable=True).method.message_count
print("拿到", got, "個；queue 裡還剩", left, "個")
conn.close()
