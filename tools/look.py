"""黑盒子：看照片、修照片（Action 3）。

    stats(image)             亮度平均、B／G／R 各自平均：照片偏暗？偏哪個顏色？
    hist(image)              灰階直方圖：0～255 每個亮度有幾個像素（256 個數字）
    esp32_look(image)        把一張正常照片變成「像 ESP32 拍的」：綠色少一截 → 偏紫
    white_balance(image)     白平衡（灰色世界）：讓整張照片 B、G、R 平均一樣
    gain(right, camera)      校正：同一個東西，正確的顏色 ÷ 攝影機拍到的顏色 → B、G、R 三個倍數
    apply_gain(image, g)     每張照片都乘上這三個倍數
    fix(image, mode, g)      照 config 修色："none"（不動）／"gray_world"／"gain"
    light(image, name)       模擬不同的燈（教學用）：purple、yellow、blue、green、none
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


def esp32_look(image, green=0.75, quality=80):
    """ESP32-CAM（OV5640 預設白平衡）的樣子：綠色少一截 → 偏紫。
    quality 是 OpenCV 的 JPEG 畫質（0～100，越大越清楚）；ESP32 config.h 的 12 是另一套刻度（越小越清楚），約等於這裡的 80。"""
    f = image.astype(np.float32)
    f[:, :, 1] = f[:, :, 1] * green
    f = f.clip(0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def white_balance(image):
    f = image.astype(np.float32)
    # 照片原本是 (高, 寬, 3)，每一格有 B、G、R 三個數字
    # 先把它變成 (高*寬, 3)，每一列就是一個像素的 B、G、R (一張長表)
    # axis=0＝直的往下算，每一欄 (column) 得到一個答案
    mean = f.reshape(-1, 3).mean(axis=0)
    # 三個平均的平均（例 138）÷ 自己 → 各乘多少，把三個拉成一樣
    f = f * (mean.mean() / mean)
    return f.clip(0, 255).astype(np.uint8)


def gamma(image, g=0.6):
    table = ((np.arange(256) / 255.0) ** g * 255).astype(np.uint8)
    return cv2.LUT(image, table)


def clahe(image, clip=2.0):
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(l)
    return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)


def gain(right, camera):
    """right：同一個東西「正確的顏色」的照片；camera：攝影機拍到的。回傳 B、G、R 三個倍數。"""
    return right.reshape(-1, 3).mean(axis=0) / camera.reshape(-1, 3).mean(axis=0)


def apply_gain(image, g):
    return (image.astype(np.float32) * g).clip(0, 255).astype(np.uint8)


def fix(image, mode="none", g=(1.0, 1.0, 1.0)):
    """Action 3-2：照設定修色。mode 不認得就不動。"""
    if mode == "gray_world":
        return white_balance(image)
    if mode == "gain":
        return apply_gain(image, np.array(g, np.float32))
    return image


LIGHTS = {"none": (1.0, 1.0, 1.0),       # 正常
          "purple": (1.0, 0.75, 1.0),    # 像教室的 ESP32：綠色少
          "yellow": (0.6, 0.85, 1.0),    # 黃燈泡：藍色少
          "blue": (1.0, 0.95, 0.75),     # 日光燈：紅色少
          "green": (0.85, 1.0, 0.8)}     # 偏綠


def light(image, name="none"):
    """模擬在某一種燈下拍到的照片（B、G、R 各乘一個數）。"""
    return apply_gain(image, np.array(LIGHTS[name], np.float32))
