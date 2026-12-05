# Workshop 參考答案（教師用）

每一格只修一具屍體；綜合格的其他具在講課時當「🔮 先猜」，也放在 `-extra/` 當加分題。
下面的輸出是 **2026-12-05 在 CPU 機器上實跑**（torch 2.14.1+cpu、ultralytics 8.4.173、opencv 5.0.0）。GPU 筆電上信心值可能差 0.01。

## Action 1

| 屍體 | 症狀（實測） | 壞在哪 |
| --- | --- | --- |
| `a1-1` | 序列埠監控視窗（115200）只有亂碼 | `Serial.begin(9600)` |
| `a1-2` | `Camera init failed with error 0x...` | `config.h` 寫成 `CAMERA_MODEL_WROVER_KIT` |
| `a1-3` | `[wifi] IP: 0.0.0.0` | 少了 `while (WiFi.status() != WL_CONNECTED)` 等待迴圈 |
| `a1-4` | fake_cam 每張 `→ 422`；`Field required`、`loc: body.file` | 寫成 `file: UploadFile`（等表單），ESP32 送的是整包 JPEG |
| `a1-6` | ESP32 `POST ... -> 404` | `SERVER_URL` 少了 `/upload` |
| `a1-7` | 25 筆全部 pending_review，持續秒數最多 0.5 | `my_track.py`：拿 `self.start[camera]` 比，應該是 `self.last[camera]` |
| `a1-7-extra/1` | server 印 108～109 次 `[detect] 載入模型`（有沒有算到暖機那張）；數字和解答一樣，但 `run_one.sh` 判 ✗「模型載入了 109 次」。教師 GPU 機：108 張 23 秒（正常 7～8 秒） | `load_model` 搬進 `upload()` |
| `a1-7-extra/2` | 平台 84 筆（open 70、pending_review 14），信心值都是 0 | `if conf == 0` 寫成 `if conf > 0` |
| `a1-7-extra/4` | 25 筆全部 open，持續秒數＝影片第幾秒（最大 8.1） | `timer.update` 搬到 `if conf == 0` 前面 |
| `a1-7-extra/5` | 有 head 的 25 張 `→ 500`；server：`404 ... localhost:8000/events`；平台 0 筆 | `PLATFORM` 寫成 8000 |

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
