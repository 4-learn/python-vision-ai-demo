"""basics 14：兩個點連成一條線，和「垂直往下」差幾度？（4-2 的軀幹角度）

    dx = 髖x - 肩x，dy = 髖y - 肩y
    math.atan2(abs(dx), abs(dy))    → 弧度（radian）
    math.degrees(…)                  → 角度（0～90）
執行（在 repo 根目錄）：
    python basics/b14_angle.py
"""
import math


def angle(shoulder, hip):
    dx = hip[0] - shoulder[0]
    dy = hip[1] - shoulder[1]
    return round(math.degrees(math.atan2(abs(dx), abs(dy))))


# 照片的 y 往下越大：站著時髖在肩膀「下面」（y 比較大）
print("站直   肩 (100, 100) 髖 (100, 200)：", angle((100, 100), (100, 200)), "度")
print("有點斜 肩 (100, 100) 髖 (130, 200)：", angle((100, 100), (130, 200)), "度")
print("45 度  肩 (100, 100) 髖 (200, 200)：", angle((100, 100), (200, 200)), "度")
print("躺平   肩 (100, 100) 髖 (200, 105)：", angle((100, 100), (200, 105)), "度")
print("彎腰   肩 (100, 150) 髖 (190, 140)：", angle((100, 150), (190, 140)), "度   ← 彎腰也很大！")
print("為什麼不用 dy / dx？躺平時 dx 很大沒問題，但站直時 dx = 0 → 除以 0")
