"""config.py：電腦這一端只改這一個檔（和 ESP32 的 config.h 一樣）。

8000 或 8001 已經被別的程式用走（例如上一門課的平台），就把這裡的數字改掉，
開 server、平台時的 --port 也要跟著改成一樣的數字。
"""
SERVER_PORT = 8000      # 收照片的 server
PLATFORM_PORT = 8001    # 舊平台

SERVER = "http://localhost:" + str(SERVER_PORT)
PLATFORM = "http://localhost:" + str(PLATFORM_PORT)

# ---- Action 2：RabbitMQ ----
MQ_HOST = "localhost"   # docker run 起來的 RabbitMQ
WORKERS = 2             # 開幾個 worker：queue 就有幾條（photos.0、photos.1 …）

# ---- 持續秒數：隔多久沒看到就算「新的一段」 ----
# fake_cam 一秒 10 張、webcam_cam 一秒約 10 張：0.5 秒
# ESP32 一秒只送 1 張：要改成 2 秒以上，不然每一張都被當成新的一段（持續秒數永遠 0）
GAP = 0.5

# ---- 除錯：每一張照片都印出偵測結果 ----
# True：server 每收一張就印「[detect] head 0.xx」或「[detect] 沒有 head」（看得到 YOLO 有沒有在辨識）
SHOW_DETECT = False

# ---- Action 3-2：照片修色（預設：不調整）----
# 每一張照片在 photo.decode() 之後、YOLO 之前修色。所有 server、worker 都會跟著用。
# 先用 python story/a3-2/tune_color.py 試過、確定比較好，才改這裡；沒有比較好就維持 "none"。
COLOR_FIX = "none"            # "none"：不調整／"gray_world"：灰色世界／"gain"：用下面的校正倍數
COLOR_GAIN = (1.0, 1.0, 1.0)  # B、G、R 三個倍數；COLOR_FIX = "gain" 才用。用 story/a3-2/white_card.py 算
