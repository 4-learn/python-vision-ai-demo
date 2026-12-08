"""黑盒子：從 17 個點判斷倒下（Action 4-2 的結果整理成函式）。

    torso_angle(kp)     肩中點 → 髖中點，離垂直幾度（0＝站直、90＝躺平）
    is_down(person)     框橫的（寬 ÷ 高 > 1.2）而且軀幹 > 60 度
"""
import math

WIDE = 1.2
TILT = 60


def torso_angle(kp):
    sx = (kp[5][0] + kp[6][0]) / 2
    sy = (kp[5][1] + kp[6][1]) / 2
    hx = (kp[11][0] + kp[12][0]) / 2
    hy = (kp[11][1] + kp[12][1]) / 2
    return round(math.degrees(math.atan2(abs(hx - sx), abs(hy - sy) + 0.001)))


def is_down(person):
    x1, y1, x2, y2 = person["box"]
    return (x2 - x1) / (y2 - y1) > WIDE and torso_angle(person["kp"]) > TILT
