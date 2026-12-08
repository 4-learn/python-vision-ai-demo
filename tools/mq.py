"""黑盒子：RabbitMQ（Action 2）。

    pack(camera, sec, data)          照片 bytes → 可以放進 queue 的 dict
    unpack(photo)                    dict → 照片 bytes
    publish(photo, key)              放進 queue；同一個 key 一定進同一條 queue（同一個 worker）
    consume(handle, worker, prefetch)
                                     worker 用：一直從 photos.<worker> 拿照片，交給 handle(photo, ack)
                                     handle 做完要自己呼叫 ack()，RabbitMQ 才會把這張刪掉
    counts()                         每條 queue 還有幾張：{"photos.0": {"ready": 3, "unacked": 1}, …}
    purge()                          清空全部 queue（測試用）

Action 5-3：壞掉的照片不能卡住 queue
    consume_line(handle, line)       handle(item, ack, reject)：reject() ＝這張放棄，搬到 photos.dead
    count_line(line)                 某一條 queue 還有幾張（ready）

Action 3-7：兩條產線用同一個 RabbitMQ
    publish_line(photo, line)        依產線放進不同的 queue：line="helmet" → photos.helmet、line="defect" → photos.defect
    consume_line(handle, line)       worker 只拿自己那條線的照片
"""
import base64
import inspect
import json
import os
import threading
import zlib

import warnings

import pika

warnings.filterwarnings("ignore", category=DeprecationWarning)   # pika 1.5 的提醒，不影響使用

import config

# 幾條 queue＝幾個 worker；測試腳本可以用環境變數 WORKERS 暫時改掉
WORKERS = int(os.environ.get("WORKERS", config.WORKERS))


def connect():
    return pika.BlockingConnection(pika.ConnectionParameters(host=config.MQ_HOST))


def queue_name(worker):
    return "photos." + str(worker)


def pick(key):
    """key（通常是攝影機名稱）→ 第幾條 queue。同一個 key 永遠得到同一個數字。"""
    return zlib.crc32(str(key).encode()) % WORKERS


def pack(camera, sec, data):
    """照片 bytes 不能直接放進 JSON：先轉成 base64 文字。"""
    return {"camera": camera, "sec": sec, "jpg": base64.b64encode(data).decode()}


def unpack(photo):
    return base64.b64decode(photo["jpg"])


_channel = None
_lock = threading.Lock()


def _open():
    global _channel
    _channel = connect().channel()
    for i in range(WORKERS):
        _channel.queue_declare(queue=queue_name(i), durable=True)


def publish(photo, key):
    """放進 photos.<pick(key)>。連線留著重複用；斷了就重連一次。"""
    body = json.dumps(photo)
    with _lock:                       # 同時很多張進來，一次只讓一張用連線
        for attempt in range(2):
            try:
                if _channel is None or _channel.is_closed:
                    _open()
                _channel.basic_publish(exchange="", routing_key=queue_name(pick(key)), body=body,
                                       properties=pika.BasicProperties(delivery_mode=2))   # 2＝存到硬碟
                return
            except pika.exceptions.AMQPError:
                if attempt == 1:
                    raise
                _open()


def consume(handle, worker=0, prefetch=1):
    conn = connect()
    ch = conn.channel()
    q = queue_name(worker)
    ch.queue_declare(queue=q, durable=True)
    ch.basic_qos(prefetch_count=prefetch)       # 一次最多先拿幾張（還沒 ack 的）

    done = [0]

    def on_message(channel, method, properties, body):
        def ack():
            channel.basic_ack(delivery_tag=method.delivery_tag)
            done[0] = done[0] + 1
            if os.environ.get("MQ_COUNT"):
                print("[mq] 做完", done[0], "張", flush=True)    # tests/check.py 靠這行知道做完了沒
        handle(json.loads(body), ack)

    ch.basic_consume(queue=q, on_message_callback=on_message)
    print("[mq] worker", worker, "等", q, "的照片…（Ctrl+C 停止）", flush=True)
    try:
        ch.start_consuming()
    except KeyboardInterrupt:
        conn.close()


def counts():
    conn = connect()
    ch = conn.channel()
    result = {}
    for i in range(WORKERS):
        q = ch.queue_declare(queue=queue_name(i), durable=True, passive=False)
        result[queue_name(i)] = q.method.message_count
    conn.close()
    return result


def purge():
    conn = connect()
    ch = conn.channel()
    for i in range(8):
        ch.queue_declare(queue=queue_name(i), durable=True)
        ch.queue_purge(queue=queue_name(i))
    conn.close()


def line_queue(line):
    return "photos." + line


def publish_line(photo, line):
    """Action 3-7：照片放進「這條產線」的 queue（routing key＝產線名稱）。"""
    body = json.dumps(photo)
    with _lock:
        for attempt in range(2):
            try:
                if _channel is None or _channel.is_closed:
                    _open()
                _channel.queue_declare(queue=line_queue(line), durable=True)
                _channel.basic_publish(exchange="", routing_key=line_queue(line), body=body,
                                       properties=pika.BasicProperties(delivery_mode=2))
                return
            except pika.exceptions.AMQPError:
                if attempt == 1:
                    raise
                _open()


def consume_line(handle, line, prefetch=1):
    conn = connect()
    ch = conn.channel()
    q = line_queue(line)
    ch.queue_declare(queue=q, durable=True)
    ch.basic_qos(prefetch_count=prefetch)
    done = [0]

    ch.queue_declare(queue=line_queue("dead"), durable=True)

    def on_message(channel, method, properties, body):
        def ack():
            channel.basic_ack(delivery_tag=method.delivery_tag)
            done[0] = done[0] + 1
            if os.environ.get("MQ_COUNT"):
                print("[mq] 做完", done[0], "張", flush=True)

        def reject():
            """Action 5-3：這張放棄：搬到 photos.dead（之後人工看），再從原本的 queue 刪掉。"""
            channel.basic_publish(exchange="", routing_key=line_queue("dead"), body=body,
                                  properties=pika.BasicProperties(delivery_mode=2))
            ack()

        if len(inspect.signature(handle).parameters) >= 3:
            handle(json.loads(body), ack, reject)
        else:
            handle(json.loads(body), ack)          # 舊的 handle(item, ack) 也能用

    ch.basic_consume(queue=q, on_message_callback=on_message)
    print("[mq]", line, "worker 等", q, "的照片…（Ctrl+C 停止）", flush=True)
    try:
        ch.start_consuming()
    except KeyboardInterrupt:
        conn.close()


def purge_lines(lines=("helmet", "defect")):
    conn = connect()
    ch = conn.channel()
    for line in lines:
        ch.queue_declare(queue=line_queue(line), durable=True)
        ch.queue_purge(queue=line_queue(line))
    conn.close()


def count_line(line):
    conn = connect()
    ch = conn.channel()
    n = ch.queue_declare(queue=line_queue(line), durable=True).method.message_count
    conn.close()
    return n
