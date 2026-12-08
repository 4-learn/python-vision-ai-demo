# Workshop 參考答案（教師用）

每一格只修一具屍體；綜合格的其他具在講課時當「🔮 先猜」，也放在 `-extra/` 當加分題。
下面的輸出是 **2026-12-05 在 CPU 機器上實跑**（torch 2.14.1+cpu、ultralytics 8.4.173、opencv 5.0.0）。GPU 筆電上信心值可能差 0.01。

## 怎麼跑

全部用 Python（Mac、Windows、Linux 一樣）：學生 `python tests/check.py <資料夾> [選項]`，教師 `python tests/run_all.py`。
2026-12-06 以前的紀錄裡寫的 `bash tests/*.sh` 已經換成 `tests/check.py`，數字不變。

## Action 1

| 屍體 | 症狀（實測） | 壞在哪 |
| --- | --- | --- |
| `a1-1` | 序列埠監控視窗（115200）只有亂碼 | `Serial.begin(9600)` |
| `a1-2` | `Camera init failed with error 0x...` | `config.h` 寫成 `CAMERA_MODEL_WROVER_KIT`（這門課的板子是 `CAMERA_MODEL_ESP32S3_N16R8`） |
| `a1-3` | `[wifi] IP: 0.0.0.0` | 少了 `while (WiFi.status() != WL_CONNECTED)` 等待迴圈 |
| `a1-4` | fake_cam 每張 `→ 422`；`Field required`、`loc: body.file` | 寫成 `file: UploadFile`（等表單），ESP32 送的是整包 JPEG |
| `a1-6` | ESP32 `POST ... -> 404` | `SERVER_URL` 少了 `/upload` |
| `a1-7` | 25 筆全部 pending_review，持續秒數最多 0.5 | `my_track.py`：拿 `self.start[camera]` 比，應該是 `self.last[camera]` |
| `a1-7-extra/1` | server 印 108～109 次 `[detect] 載入模型`（有沒有算到暖機那張）；數字和解答一樣，但 `run_one.sh` 判 ✗「模型載入了 109 次」。教師 GPU 機：108 張 23 秒（正常 7～8 秒） | `load_model` 搬進 `upload()` |
| `a1-7-extra/2` | 平台 84 筆（open 70、pending_review 14），信心值都是 0 | `if conf == 0` 寫成 `if conf > 0` |
| `a1-7-extra/4` | 25 筆全部 open，持續秒數＝影片第幾秒（最大 8.1） | `timer.update` 搬到 `if conf == 0` 前面 |
| `a1-7-extra/5` | 有 head 的 25 張 `→ 500`；server：`404 ... localhost:8000/events`；平台 0 筆 | `PLATFORM` 寫成 8000 |

### 1-1～1-3：路線 A（筆電鏡頭）、C（影片）

| 屍體 | 症狀（實測） | 壞在哪 |
| --- | --- | --- |
| `a1-1-webcam` | 找到 0 個鏡頭 | `range(0)` |
| `a1-2-webcam` | `cv2.error: could not find a writer for the specified extension` | 檔名 `webcam.jgp` |
| `a1-3-webcam` | 留下 0 張 | `now - last <= EVERY`（判斷寫反） |
| `a1-1-video` | 打不開： data/video/helmet.mp3 | 副檔名 `.mp3` |
| `a1-2-video` | 拿不到第 3 秒 | `SEC * fps * 10`：跳到第 900 格 |
| `a1-3-video` | 讀了 1 格，留下 1 張 | `i = i + 1` 縮排進 `if` |

鏡頭的程式在老師機用 `python tests/fake_webcam.py webcam/a1_1_find.py`（helmet.mp4 假裝鏡頭 0）跑。
路線 A 走到 1-7：`python tests/check.py story/a1-7 --webcam 22 --fake` → 36 張、5 筆（open 1、pending_review 4）。真的鏡頭沒有標準答案。

ESP32 一秒只送 1～3 張：`config.py` 的 `GAP` 要改成 2，不然持續秒數永遠 0（`SEND_EVERY_MS` 已改成 200）。

### a1-7 修好後（解答）

```
第一輪（平台還沒有判斷器，只看信心值 0.8／0.5）：25 筆：只記錄 15、pending_review 10
python platform/fit_judge.py：該叫 20 筆、不該叫 5 筆；切在 duration <= 0.70
第二輪（判斷器）：25 筆：open 16、pending_review 9
2.1 秒，持續 0.0 秒 → pending_review
3.0 秒，持續 0.9 秒 → open
4.6 秒，持續 2.5 秒 → open
7.6 秒，持續 0.0 秒 → pending_review
8.1 秒，持續 0.5 秒 → pending_review
```

和 Homework（A 模式）比：Homework 是 24 筆、open 16、pending_review 8。
B 模式多了 1 筆（2.1 秒、7.8 秒多抓到，8.2 秒沒抓到），因為照片多壓了一次 JPEG。**open 一樣 16 次。**

## 教師機實測（2026-12-05，4-learn，GPU）

fake_cam 108 張：解答 7～8 秒；`a1-7-extra/1` 23 秒。其餘數字和 CPU 機完全一樣。

## Action 2：很多台也不卡

實測機：教師機 4-learn（i7-8565U，4 核心，**沒有 GPU**）＋ RabbitMQ 4.4.1（docker）。一次跑完：`python tests/run_all.py 2`。

| 格 | 解答（實測） | 屍體症狀（實測） | 壞在哪 |
| --- | --- | --- | --- |
| 2-1 | `race.py`：4 台×10 張 3.1 秒，每張等 0.28 秒；/health 0.01 秒，看到排隊最多 4 張 | （量測題，沒有屍體） | — |
| 2-2 | `mq_ping.py`：程式連 5672 ✓、管理網頁 15672 ✓（RabbitMQ 4.4.1） | 管理網頁 ✓，但程式 ✗ `IncompatibleProtocolError` | `PROGRAM_PORT = 15672`：程式敲到管理網頁的門（HTTP），聽不懂 AMQP |
| 2-3 | `mq_hello.py`：拿到 5 個、剩 0 個 | 拿到 0 個、剩 5 個 | `basic_get` 的 queue 名稱寫成 `"Hello"`（大小寫不同就是另一條） |
| 2-4 | 1 個 worker：fake_cam 2 秒送完、queue 17 秒清空；25 筆 open 16、pending_review 9 | `✗ queue 卡住了：107 張在排隊、1 張拿走了沒 ack`；平台 0 筆 | worker 少了 `ack()`（prefetch=1：沒 ack 就不給下一張） |
| 2-5 | 2 台、2 個 worker：各 25 筆；50 筆 open 32、pending_review 18 | 50 筆只有 open 6、pending_review 44 | publish 用 `x_sec` 當 key：同一台的照片分到兩個 worker，各自的 Timer 只看到一半，持續秒數一直斷 |
| 2-6 | `compare.py`：.pt 49 ms／張、25 張有 head；.onnx 85 ms／張、24 張；信心值最多差 0.25 | .onnx 38 ms／張但**只有 9 張有 head**，最多差 0.7 | `export(imgsz=320)`：用小照片匯出，推論時被縮成 320，看不到小的頭 |
| 2-7 | 2 台、2 個 worker、ONNX：各 24 筆；48 筆 open 32、pending_review 16（47 秒） | 48 筆全部 pending_review | `timer = track.Timer()` 寫進 `handle()` 裡：每張都是新的 Timer，持續秒數永遠 0 |
| 2-7-extra/1 | | fake_cam 全部 200，但 `✗ queue 卡住了：做完 0 ／ 216 張；還有 0 張在排隊`：照片根本沒進 queue | `run_in_threadpool(...)` 前面少了 `await`：根本沒放進 queue |
| 2-7-extra/2 | | `✗ queue 卡住了：214 張在排隊、2 張拿走了沒 ack` | `ack()` 縮排進 `if conf > 0`：沒 head 的照片永遠不 ack |
| 2-7-extra/4 | | `✗ queue 卡住了：108 張在排隊`；平台 24 筆（只有一台） | 拿掉了讀 `sys.argv` 那兩行：兩個 worker 都是 0 號，photos.1 沒人拿 |
| 2-7-extra/5 | | 每台 25 筆（50 筆 open 32、pending_review 18），不是 ONNX 的 24 筆 | worker 少了 `MODEL.with_suffix(".onnx")`：還在用 .pt |

### 要老實說的

- **ONNX 在這台反而比較慢**（.pt 49 ms、.onnx 85 ms）。ultralytics 的 .pt 在 CPU 上已經很快；ONNX 的好處要到 Action 5／邊緣裝置（TensorRT、量化）才明顯。這一格教的是「換格式前後都要量」。
- ONNX 版少抓 1 格（25 → 24），所以 2-6 以後的解答是 24 筆、open 16、pending_review 8。**open 一樣是 16 次。**
- 2-2 的差別在 4 核心機器上只有 0.2～0.7 秒（4、8 台）；學生的筆電越慢越明顯。看「排隊看到 0 張」最準：卡住的 server 只有閒下來才回得了 /health。
- RabbitMQ 4 的 queue **一定要 `durable=True`**，不然會被拒絕（`transient_nonexcl_queues` is deprecated）。

## Mac 實測（2026-12-06，教師 MacBook Pro，Python 3.14）

- `webcam/a1_1_find.py`：找到 2 個鏡頭（1920×1080）；第 2 個多半是 iPhone 接續互通相機。試第 3 個時會印 `OpenCV: out device of bound`、`camera failed to properly initialize!`：Mac 的鏡頭驅動直接印的，關不掉，可以忽略
- `a1_2_photo.py`：1920×1080、189 KB；`a1_3_rate.py`：一秒約 30 格、留下 10 張
- 踩到的坑（都已修）：
  - zsh 不把行尾 `#` 當註解：`pip install -r requirements.txt  # 說明` → `Invalid requirement: '#'`。**給學生貼的指令，行尾不要放註解**
  - macOS 內建 bash 3.2：`$PP）` 會把中文字的半個位元組當成變數名稱 → `PP�: unbound variable`。變數後面接中文一律寫 `${PP}`
  - 舊平台收到第一筆事件才載入 scikit-learn，Mac 上超過 5 秒 → server 送事件逾時、回 500。平台啟動時先 `import sklearn.tree`

## ESP32-S3 實機（2026-12-06，教師 Mac，Arduino IDE 2.3.11、esp32 4.0.0）

板子：ESP32-S3 CAM N16R8（雙 Type-C、OV5640）。**插「USB UART」那一邊**（Mac：`/dev/cu.usbmodem5CF80427931`）。
工具選單：ESP32S3 Dev Module、USB CDC On Boot = Disabled、PSRAM = OPI PSRAM、Flash Size = 16MB。
- 1-1 `a1_1_hello`：上傳成功（`Hash of data verified`、`Hard resetting via RTS pin...`）
- 選錯開發板（ESP32 Dev Module、AI Thinker）：`A fatal error occurred: This chip is ESP32-S3, not ESP32`
- 重裝 esp32 套件後：`Compilation error: 平台 'esp32:esp32' 沒找到` → 關掉 Arduino IDE 再開就好
- 相機腳位用 ESP32-S3-EYE 那組（`CAMERA_MODEL_ESP32S3_N16R8`）：**1-2 實拍成功**
  ```
  [cam] sensor 0x5640, psram 8192 KB
  [cam] 640x480, 19 KB
  ```
- 第一版 `a1_2_photo` 沒檢查 `take_photo()` 回傳 NULL：拍不到時讀 `fb->width` 會當掉、一直 `Rebooting...`。已加 `if (!fb)`
- 1-4 `a1_4_upload`：**實機送照片成功**（教室 2.4G Wi-Fi，server 在 Mac `192.168.1.x`）
  - ESP32：一直 `[cam] POST http://192.168.1.x:8000/upload -> 200`
  - Mac：`python measure.py` → `cam-01 162 張 11.0 KB 2.5 張/秒`（VGA、JPEG 品質 12）
  - 照片偏紫、偏暗：OV5640 預設白平衡，Action 3 的 OpenCV 補光會用到
- 踩到的坑：**附近有兩個同名 Wi-Fi**（iPhone 熱點和路由器都叫 `IoT`）。Mac 連熱點（172.20.10.x），ESP32 連到路由器（192.168.0.x）→ 一直 `-1`。
  `a1_4_upload` 已改成 `-1` 時印出 ESP32 自己的 IP，前三段和 `SERVER_URL` 不同就是不同網路。
- 1-6 隧道：教師 Mac 原本就有 cloudflared（另一個用途的通道），`~/.cloudflared/config.yml` 的最後一條是「其他一律 404」。
  直接 `cloudflared tunnel --url ...` 會讀到它 → 外面打 `/health`、`/upload` 都 404。
  解法：`cloudflared tunnel --config /dev/null --url http://localhost:8000`（Windows 用 `NUL`）。這台機器實測 `--config /dev/null` 可以開、外面打得進來（200）。
  `ERR Configuration file /dev/null was empty` 是提示，不影響。
  `quick tunnel provisioning failed with status 429`：trycloudflare 限流，短時間開太多次，等幾分鐘再開。

## Action 3：看不清楚 → 看懂影像 → 看出瑕疵（2026-12-08，教師機 4-learn 實測）

一次跑完：`python tests/run_all.py 3`（14 項全部 OK；3-7 要 RabbitMQ）。
瑕疵資料：MSDD 金屬表面瑕疵（Roboflow msdd-prompt-learning v9，CC BY 4.0；清理版 huggingface `rltjr/metal-surface-defect-v1`），`tools/dataset.py` 第一次用自動下載到 `data/msdd/`（93 MB，不進 git）。

| 格 | 解答（實測） | 屍體症狀 | 壞在哪 |
| --- | --- | --- | --- |
| 3-1 | ESP32 照片 G 116、B 139、R 142（偏紫）；影片 G 150 | `AttributeError: 'NoneType' object has no attribute 'shape'` | bytes 直接丟 `cv2.imread`（要檔名）；要 `np.frombuffer`＋`cv2.imdecode` |
| 3-2 | 54 張：原本 14、偏紫 1、灰色世界 9、校正 14 張有 head；校正倍數 [1, 1.34, 1] | 校正倍數 G 0.75，修過反而更紫：1 張 | `look.gain(purple[0], frames[0])` 參數放反 |
| 3-3 | stain.jpg NG（3 個，面積 215/229/1251）；ok.jpg OK；ok 亮度 ×0.8 變 NG；考試 50 張準確率 0.44 | 兩張都 NG，面積 17～18 萬（整個零件） | `THRESH_BINARY`，要 `THRESH_BINARY_INV` |
| 3-4 | 自己算和 `filter2D` 一樣（True）；MobileNet 第一層 16 個 3×3 | 自己算全 0，一樣嗎？False | `image[x:x+3, y:y+3]`，要 `[y, x]` |
| 3-5 | MobileNet 遷移學習 OK/NG：第 8 輪 0.78（4-learn 約 3 分鐘；每次差一點） | 越練越低，第 8 輪 0.52 | `Adam(model.features.parameters())`：給了凍住的層 |
| 3-6 | `models/defect-best.pt`（yolo11n、imgsz 320、25 輪、4-learn 51 分鐘、val mAP50 0.51；Stain 0.94、Scratch 0.23）；stain.jpg 找到 Stain 0.91；考試 50 張 0.90 | 準確率 0.1（5／50） | OK／NG 答案放反 |
| 3-7 | cam-01 25 筆（open 16、pending 9，和 Action 1 一樣）；line-a 26 筆（open 22、pending 4） | cam-01 107 筆、open 106；helmet worker 0 張、defect worker 133 張 | `x_line` 預設 `"defect"`：安全帽照片被送到瑕疵模型 |

做 3-2 時的發現（簡報 p「老師實測：偏紫，抓不到 head」）：同一段影片 108 張，只變暗 ×0.3 → 15 張、只 JPEG 爛 → 16 張，**只偏紫（綠 ×0.75）→ 2 張**。安全帽模型對顏色最敏感。CLAHE、gamma 對偏紫幾乎沒用，要修顏色（白平衡或校正）。

三種方法比較（同一份 50 張）：傳統 0.44、CNN 0.78、YOLO 0.90。

### 3-7 加分屍體（4-learn 實測；`python tests/check.py corpses/a3-7-extra/N --lines`）

| 屍體 | 症狀 | 壞在哪 |
| --- | --- | --- |
| extra/1 | 瑕疵線 0 筆、queue 卡住（做完 108／158 張） | `defect_worker.py`：`ack()` 縮排進 `if found:` → 沒瑕疵的照片不 ack，prefetch=1 卡死 |
| extra/2 | 安全帽線 0 筆、瑕疵線 13 筆，queue 卡住（做完 50／158） | `helmet_worker.py`：`consume_line(handle, "defect")` → 兩個 worker 搶瑕疵照片，安全帽照片沒人拿 |
| extra/3 | 安全帽線正常，瑕疵線 0 筆 | `defect_worker.py`：載入 `MODEL`（安全帽模型）→ 金屬零件上找不到 head |
| extra/4 | 瑕疵線 26 筆全部 pending_review，open 0 | `defect_worker.py`：用 `make_event`（安全帽事件，duration 0）→ 平台交給判斷器，持續 0 秒不叫人；要 `make_defect_event` |

## Action 4：跌倒：一張照片不夠，要看時間（2026-12-08，教師機 4-learn 實測）

影片 `data/video/fall.mp4`、`shoelace.mp4`、`two.mp4`：AI 生成（grok-imagine-video），不是真實人物（見 `data/video/README.md`）。
模型 `models/yolo11n-pose.pt`（Ultralytics，AGPL-3.0）。一次跑完：`python tests/run_all.py 4`（4-7 要 RabbitMQ）。

| 格 | 解答（實測） | 屍體症狀 | 壞在哪 |
| --- | --- | --- | --- |
| 4-1 | fall.mp4 第 2 秒頭比腳高 239 像素、第 6 秒 16 像素 | 頭比腳高 -239 | `kp[0][1] - ankle_y`：照片 y 往下越大 |
| 4-2 | fall 第 4 秒起「倒下」（寬高 1.4→2.3、角度 63→88）；shoelace 角度 78～87 但寬高 0.6～0.7 → 不算；two 都不算 | shoelace 第 1～6 秒全部「倒下」 | `or`，要 `and` |
| 4-3 | two.mp4 一秒 2 張：id 1、2，跳很遠 0 次 | 交錯後 id 互換，跳很遠 8 次 | `persist=False` |
| 4-4 | 第 4～5.5 秒全黑，回來還是 id 1、2（track_buffer 10） | 回來變 id 3、4（共 4 個人） | `BUFFER = 1` |
| 4-5 | fall 8.5 秒 id 2 躺了 3 秒 → 報警 1 次；shoelace 0、two 0 | fall 報警 0 次 | `if True:` 每張都重設開始時間 |
| 4-6 | 臉清晰度 641→1.8、1079→1.9；存檔讀回 6.1、10.5 | 存下來的檔案 661.8、1115.5（沒糊） | `imwrite(…, image)`：存了原圖 |
| 4-7 | 沒判斷器（規則）：room-b 綁鞋帶誤報 open 6；fit 學到 `wide <= 1.35` → 有判斷器：room-a 16 筆 open 14、room-b 12 筆 open 0 | 第二輪全部「只記錄」，open 0 | `fit_care_judge.py` 存 `high 70、low 30`（應該 0.7、0.3）：機率永遠到不了 |

實測發現：fall.mp4 跌倒那一下（4.5→5 秒），框從直的變橫的，ByteTrack 把他當成新的人（id 1 → 2）。所以狀態機要從「倒下那一刻」開始算，不能假設同一個人全程同一個 id。

### 4-7 加分屍體（`python tests/check.py corpses/a4-7-extra/N --care`）

| 屍體 | 症狀 | 壞在哪 |
| --- | --- | --- |
| extra/1 | 有判斷器後：跌倒 open 0，綁鞋帶反而 open 3 | `fit_care_judge.py` 標答案標成 room-b |
| extra/2 | 第一輪 room-b 只收到少數幾筆、room-a 17 筆；第二輪綁鞋帶 open 5 | 兩台攝影機共用一個 pose 模型：追蹤把兩支影片的人混在一起 |
| extra/3 | 第一輪 room-a 只有 8 筆；判斷器「真的倒下 0 筆」，第二輪全部只記錄 | `care_worker.py` 角度判斷寫反（`> TILT` 才清掉）：送的是站著的人 |
| extra/4 | 照護照片全部被 server 拒收，queue 做完 0／50 | `main.py` 的 LINES 少了 `"care"` |

## Action 5：從 demo 到上線＋Homework（2026-12-08，教師機 4-learn 實測）

要先開：RabbitMQ（`docker start vision-mq`）、PostgreSQL：
`docker run -d --name vision-db --restart unless-stopped -p 5433:5432 -e POSTGRES_USER=vision -e POSTGRES_PASSWORD=vision -e POSTGRES_DB=vision postgres:16`
（4-learn 的 5432 已有別的資料庫 `events-db`，所以用 5433。）平台新增欄位 kind、wide、label：舊的 `story/my/platform/events.db` 要刪掉。
一次跑完：`python tests/run_all.py 5`（20 項全部 OK）。

| 格 | 解答（實測） | 屍體症狀 | 壞在哪 |
| --- | --- | --- | --- |
| 5-1 | 32 個 worker × 50 筆：PostgreSQL 1600 筆、0 失敗、3.3 秒（SQLite：1598 筆、2 筆 ReadTimeout、`database is locked`、13.9 秒） | 平台說用的是 sqlite | `start_platform.sh` 的環境變數寫成 `DATABASE_URL`（平台找 `DB_URL`） |
| 5-2 | cam-02 第 6 秒掛掉 → 第 14 秒 camera_offline（只報一次） | 離線的攝影機 [] | `cam in reported`，要 `not in` |
| 5-3 | 10 張（第 3 張壞）：做完 9 張、photos.dead 1、photos.care 剩 0 | 做完 2 張、dead 0、care 剩 7 | 壞照片沒 `reject()` |
| 5-4 | attack.py：`200 401 401 413 415 400 429` | `200 401 200 …`（冒充成功） | `x_api_key not in KEYS.values()`：要比對這一台的鑰匙 |
| 5-5 | PATCH confirmed／false_alarm → 200，maybe → 400 | 按「誤報」→ 400 | `dashboard.html` 送 `false-alarm`（減號） |
| 5-6 | 3／3 模型 sha256 對得上（models/SHA256SUMS） | 0／3 | `h.update(str(path).encode())`：算到檔名 |
| 5-7 | PostgreSQL；壞人 [401, 401]；133 張全部 200；cam-01 25 筆（open 16、pending 9）；room-a 16 筆；心跳 cam-01、room-a；photos.dead 1 | queue 卡住（25／134）、cam-01 0 筆、dead 0 | `helmet_worker.py` 壞照片沒 `reject()` |
| Homework | 看板 label 25 筆（確認 20、誤報 5）：舊的 0.85、新的 0.62 → 不換 | 舊 0.15、新 0.77 → 換上去 | `y = (label == "false_alarm")`：0／1 顛倒 |

### 5-7 加分屍體（`python tests/check.py corpses/a5-7-extra/N --prod`）

| 屍體 | 症狀 | 壞在哪 |
| --- | --- | --- |
| extra/1 | 壞人 [401, 200]；photos.dead 2 張 | `main.py`：`x_api_key not in KEYS.values()` |
| extra/2 | room-a 25 張全部 401；心跳只有 cam-01 | `keys.py` 少了 room-a |
| extra/3 | 心跳變成 ['care', 'helmet'] | `heartbeat(x_line)`，要 `x_camera_id` |
| extra/4 | 93 張 429；cam-01 只剩 8 筆 | `PER_SECOND = 1` |

Homework 的發現：資料只有 25 筆（誤報 5 筆），一半拿去考，新判斷器反而比舊的差 → 這正是要「先比新舊再換」的原因。繳交題要學生多送幾台再試。


### 3-2 改版（2026-12-08）：修色寫進 config，預設不調整

教師要求：所有修色參數寫進 `config.py`，預設不調整；workshop 用建議值試、用腳本測，比較好才開。

- `config.py`：`COLOR_FIX = "none"`（"none"／"gray_world"／"gain"）、`COLOR_GAIN = (1.0, 1.0, 1.0)`
- `tools/photo.decode()` 照 `COLOR_FIX` 修色：**所有 server、worker 一起生效**；預設 none → Action 1～5 的答案完全不變（實測 decode 結果逐格相同）
- `story/a3-2/white_card.py`：白紙照片 → 印出 `COLOR_GAIN`（`--demo purple` 得 `(0.92, 1.22, 0.92)`）
- `story/a3-2/tune_color.py --light 燈`：none／gray_world／gain 各跑 54 張，選最接近「正確顏色時 14 張」的；都沒比較好就建議維持 none
- `tools/look.light()`：模擬 purple（ESP32）、yellow（黃燈泡）、blue（日光燈）、green

實測（54 張，正確顏色 14 張）：

| 燈 | none | gray_world | gain（偏紫時拍的白卡 0.92, 1.22, 0.92） | 建議 |
| --- | --- | --- | --- | --- |
| purple | 1 | 9 | 13 | gain |
| yellow | 12 | 9 | 1 | none |
| blue | 9 | 9 | 0 | none |
| green | 4 | 9 | 0 | gray_world |

結論：**校正倍數只在拍白卡的那盞燈下有效；換燈不重拍，比不修還糟**。

| 格 | 解答 | 屍體症狀 | 壞在哪 |
| --- | --- | --- | --- |
| 3-2 | `tune_color.py --light yellow` → 建議維持 none（12 張，修了沒比較好） | 建議改成 gain，但 12 → 12 沒變好 | `best = "gray_world"`：沒把「不調整」當起點，永遠不會建議 none |


### 用自己 ESP32 錄的素材（2026-12-08）

- `story/a1-4/record_video.py 攝影機 [一秒幾張]`：把 server 存的 `story/my/photos/攝影機/*.jpg` 照時間串成 `story/my/攝影機.mp4`（`cv2.VideoWriter`）
- `fake_cam.py 名稱 影片`：第二個參數改送別的影片（自己錄的每張都送；helmet.mp4 照舊每 3 格送 1 張）
- `story/a3-2/tune_color.py --video 影片`：用自己錄的影片比 none／gray_world／gain；沒有正確顏色可比，改成「找到越多越好」
- 實測（helmet 偏紫 54 張 → 存成照片 → record_video → tune_color）：none 2、gray_world 9 → 建議 gray_world
- 上課示範用的「ESP32 錄下來的」影片：`data/video/helmet_purple.mp4`（`story/a3-2/make_purple_video.py`：helmet.mp4 一秒 5 張、綠 × 0.75，固定一支，每次結果一樣）
  `tune_color.py --video data/video/helmet_purple.mp4`：none 2、gray_world 9、gain（未校正）2 → 建議 gray_world
