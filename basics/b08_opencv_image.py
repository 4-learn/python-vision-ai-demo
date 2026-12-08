"""basics 08：OpenCV 讀照片、轉灰階、存檔

    cv2.imread(檔名)                         讀檔案 → 陣列（讀不到回 None，不會報錯！）
    cv2.imdecode(np.frombuffer(bytes, np.uint8), cv2.IMREAD_COLOR)
                                             bytes（server 收到的）→ 陣列
    cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)    彩色 → 灰階
    cv2.resize(img, (寬, 高))                改大小
    cv2.imwrite(檔名, img)                   存檔
執行（在 repo 根目錄）：
    python basics/b08_opencv_image.py
"""
import cv2
import numpy as np

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)    # 不要印 OpenCV 自己的警告

# 1. 從檔案讀
img = cv2.imread("data/esp32/esp32_purple.jpg")
print("1. imread：", img.shape, img.dtype)
print("   讀不存在的檔案：", cv2.imread("no_such_file.jpg"), "← 是 None，不會報錯")

# 2. 從 bytes 讀（server 收到的是 bytes，不是檔案）
data = open("data/esp32/esp32_purple.jpg", "rb").read()
print("2. bytes：", len(data), "個，開頭", data[:2].hex(" "), "（JPEG 一定是 ff d8）")
img2 = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
print("   imdecode：", img2.shape, "；和 imread 一樣嗎？", np.array_equal(img, img2))

# 3. 灰階、縮小
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
small = cv2.resize(img, (160, 120))
print("3. 灰階：", gray.shape, "（少了顏色那一維）；縮小：", small.shape)

# 4. 存檔
cv2.imwrite("story/my/basics_gray.jpg", gray)
print("4. 存好 story/my/basics_gray.jpg")
