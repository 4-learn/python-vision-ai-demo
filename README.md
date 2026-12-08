# 影像AI進階實戰（B 模式）

ESP32-CAM 只拍照 → 照片 POST 到伺服器 → 伺服器跑 YOLO → 送進上一門課的舊平台 → 判斷器決定叫不叫人。

```
ESP32-CAM／fake_cam.py ──照片──▶ server（8000）：YOLO、持續秒數 ──事件──▶ 舊平台（8001）：判斷器、資料庫
```

## 安裝

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows（PowerShell）：

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

- 第一次 `Activate.ps1` 被擋（「已停用指令碼執行」）：先跑 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，按 Y
- Windows 用 `python`，不是 `python3`；路徑的 `/` 寫成 `\` 也可以
- 複製解答：`Copy-Item -Recurse story\a1-7 story\my\a1-7`（Mac：`cp -r story/a1-7 story/my/a1-7`）
- 第一次開 server 會跳 Windows 防火牆：按「允許」，不然 ESP32 連不進來
- **注意：Windows 沒有實測過**（教師手邊沒有 Windows），遇到問題請回報

> ⚠️ Mac（zsh）貼指令時，**行尾不要有 `# 註解`**：zsh 預設不把 `#` 當註解，`pip install -r requirements.txt  # 說明` 會把 `#` 當成套件名稱，出現 `Invalid requirement: '#'`。

## 目錄

| 資料夾 | 內容 |
| --- | --- |
| `tools/` | 黑盒子：`cam`、`photo`、`detect`、`track`、`alert`（上課只看輸入、輸出） |
| `story/aN-M/` | Action N 第 M 格的解答；`cp` 到 `story/my/` 再改，原檔不動 |
| `corpses/aN-M/` | 那一格的屍體：只壞一個地方 |
| `corpses/aN-M-extra/` | 綜合格的加分題 |
| `esp32/` | 燒進 ESP32 的程式；學生只改 `config.h` |
| `platform/` | 舊平台（綜合 Workshop 2 的 `platform_db.py`），port 8001 |
| `config.py` | 電腦這端只改這個：`SERVER_PORT`、`PLATFORM_PORT` |
| `fake_cam.py` | 路線 C：用 `data/video/helmet.mp4` 假裝攝影機（每次結果一樣，對答案用） |
| `webcam_cam.py` | 路線 A（筆電鏡頭）：OpenCV 讀鏡頭，送的東西和 ESP32 一樣 |
| `webcam/`、`video/` | 路線 A、C 的 1-1～1-3 練習（每個人 A、B、C 三種都做；ESP32 是 `esp32/`） |
| `reference/` | 上一門課沒教到的章節（OpenCV、EZCam、CNN 第一層、pose），之後的 Action 參考用 |

## Action 1：照片從攝影機走到伺服器

三條路送的都是同一個 `POST /upload`：A 筆電鏡頭（`webcam_cam.py`）、B ESP32-CAM（`esp32/`）、C 影片（`fake_cam.py`）。只有 C 每次結果一樣、可以對答案，大家先用 C 確定 server 是對的。

```bash
# 終端機 1：舊平台
python -m uvicorn --app-dir platform platform_db:app --port 8001
# 終端機 2：收照片的 server
python -m uvicorn --app-dir story/a1-7 main:app --host 0.0.0.0 --port 8000
# 終端機 3：假攝影機（每個人都先跑這個對答案）
python fake_cam.py
```

> ⚠️ port 預設 8000（server）、8001（平台），寫在 `config.py`。被別的程式佔走（例如上一門課的 `platform_db.py` 也用 8000）：關掉它，或改 `config.py` 換一個數字，開 uvicorn 的 `--port` 也跟著改。查是誰：Mac 用 `lsof -i :8000`，Windows 用 `netstat -ano | findstr :8000`。

對答案（自動開關三個終端機，Mac、Windows 都一樣）：`python tests/check.py story/a1-7`，屍體：`python tests/check.py corpses/a1-7`。

## Action 2：很多台也不卡

```bash
# RabbitMQ：一次就好，之後它會一直開著（瀏覽器 http://localhost:15672，帳號密碼 guest）
docker run -d --name vision-mq -p 5672:5672 -p 15672:15672 rabbitmq:4-management

# 做出 models/helmet-best.onnx
python story/a2-6/export_onnx.py
# 終端機 1
python -m uvicorn --app-dir platform platform_db:app --port 8001
# 終端機 2
python -m uvicorn --app-dir story/a2-7 main:app --host 0.0.0.0 --port 8000
# 終端機 3
python story/a2-7/worker.py 0
# 終端機 4
python story/a2-7/worker.py 1
# 終端機 5
python fake_cam.py cam-01
# 終端機 6
python fake_cam.py cam-04
```

對答案：`python tests/check.py story/a2-7 --workers 2 --cameras cam-01 cam-04 --onnx`。

教師驗收：`python tests/run_all.py`（Action 1、2 所有解答和屍體，約 15 分鐘），結果在 `story/my/run_all-report.txt`。

## 影片

`data/video/helmet.mp4`：YouTube Shorts「Helmet Dur Ho」<https://www.youtube.com/shorts/D5YCzjMCqyE>，版權屬原作者，只作課堂示範。

## 授權

`ultralytics` 是 AGPL-3.0：課堂使用沒問題；商用要另外取得授權。

## Action 3：看不清楚 → 看懂影像 → 看出瑕疵

- 3-1～3-2：`tools/look.py`（stats、hist、white_balance、gain）；ESP32 實拍照片在 `data/esp32/`
- 3-3～3-6：瑕疵資料集 `tools/dataset.py`（第一次自動下載，約 93 MB）；老師練好的瑕疵模型 `models/defect-best.pt`
- 3-7：兩條產線 `story/a3-7/`（server 看 `X-Line` 分流到 `photos.helmet`、`photos.defect`）；檢查攝影機 `fake_defect_cam.py`

對答案：`python tests/check.py story/a3-7 --lines`；教師驗收：`python tests/run_all.py 3`。

## Action 4：跌倒：一張照片不夠，要看時間（照護機構）

- 影片：`data/video/fall.mp4`、`shoelace.mp4`、`two.mp4`（AI 生成，不是真實人物）
- 黑盒子：`tools/pose.py`（YOLO-pose、追蹤、臉的框）、`tools/fall.py`（寬高比、軀幹角度）
- 4-7：照護線 `story/a4-7/`（`X-Line: care` → `photos.care` → `care_worker.py`）；照護攝影機 `fake_care_cam.py`；平台多了照護判斷器 `care_judge.joblib`

對答案：`python tests/check.py story/a4-7 --care`；教師驗收：`python tests/run_all.py 4`。

## Action 5：從 demo 到上線＋Homework

- 要開：RabbitMQ、PostgreSQL（`vision-db`，port 5433；指令在 WORKSHOP.md）
- 平台：`DB_URL` 環境變數換資料庫、`/heartbeat`、`/cameras`、`PATCH /events/{id}`、看板 `http://localhost:8001/`（`platform/dashboard.html`）
- 攝影機：`CAM_KEY`（每台自己的鑰匙）、`CAM_FPS`（一秒送幾張）兩個環境變數
- 交接：`models/SHA256SUMS`、`python story/a5-6/handover.py`

對答案：`python tests/check.py story/a5-7 --prod`、`python tests/check.py story/homework --homework`；教師驗收：`python tests/run_all.py 5`。
