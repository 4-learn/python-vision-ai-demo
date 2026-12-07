"""（屍體用）tools/look.py 的複本：只壞一個地方。

    stats(image)             亮度平均、B／G／R 各自平均：照片偏暗？偏哪個顏色？
    hist(image)              灰階直方圖：0～255 每個亮度有幾個像素（256 個數字）
    esp32_look(image)        把一張正常照片變成「像 ESP32 拍的」：偏紫、縮小、JPEG 壓很爛
    white_balance(image)     白平衡：讓 B、G、R 平均一樣（灰色世界）
    gamma(image, g)          g < 1 變亮、g > 1 變暗（暗的地方變化比較大）
    clahe(image)             局部對比加強：只動亮度，不動顏色
"""
import cv2
import numpy as np


def stats(image):
    b, g, r = image.reshape(-1, 3).mean(axis=0)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).mean()
    return {"gray": round(float(gray), 1), "B": round(float(b), 1), "G": round(float(g), 1), "R": round(float(r), 1)}


def hist(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten().astype(int)


def esp32_look(image, green=0.75, quality=12):
    """ESP32-CAM（OV5640 預設白平衡）的樣子：綠色少一截 → 偏紫；JPEG 品質 12。"""
    f = image.astype(np.float32)
    f[:, :, 1] = f[:, :, 1] * green
    f = f.clip(0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def white_balance(image):
    f = image.astype(np.float32)
    mean = f.reshape(-1, 3).mean(axis=0)
    f = f * (mean / mean.mean())
    return f.clip(0, 255).astype(np.uint8)


def gamma(image, g=0.6):
    table = ((np.arange(256) / 255.0) ** g * 255).astype(np.uint8)
    return cv2.LUT(image, table)


def clahe(image, clip=2.0):
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(l)
    return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
