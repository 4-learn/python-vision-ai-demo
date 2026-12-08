# basics：新工具的最小範例

這門課用到一些之前沒學過的套件。每一個都先在這裡用最短的程式跑一次，再進正式的格子。
每一支都能直接執行（在 repo 根目錄）：`python basics/檔名.py`

| 檔案 | 用在 | 學什麼 |
| --- | --- | --- |
| b01_path.py | 1-4 起每一支 | `sys.path.append`、`Path(__file__)`：在哪一層執行都找得到 tools/ |
| b02_opencv_video.py | 1-1～1-3（A、C 路線） | `cv2.VideoCapture`：讀影片、讀鏡頭、存一張照片 |
| b03_echo_server.py＋b03_requests.py | 1-4 | `requests.post`：送 bytes＋headers 給 server |
| b04_threading.py | 2-1 | `threading.Thread`：同時做好幾件事 |
| b05_docker.txt | 2-2 | Docker 常用的 6 個指令 |
| b06_async.py | 2-4 | `async def`、`await`：等的時候讓別人先做 |
| b07_numpy.py | 3-1 | NumPy 陣列：shape、dtype、[y, x]、切片、平均 |
| b08_opencv_image.py | 3-1 | `cv2.imread`、`imdecode`、`cvtColor`、`imwrite` |
| b09_opencv_tools.py | 3-3 | 模糊、二值化、找輪廓、量面積、畫輪廓 |
| b10_conv_pictures.py | 3-4 | 卷積的圖：照片＝數字、kernel 滑過去、四種 kernel 的結果 |
| b11_torch.py | 3-5 | PyTorch：tensor、模型、loss、optimizer、訓練迴圈 |
| b12_cnn_layers.py | 3-5 | 一張照片走過 CNN：每一層的大小、第一層看到什麼、ImageNet 猜什麼 |
