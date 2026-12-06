"""這個黑盒子要打開來看：就是 Homework 的 TODO 1～3，只是每台攝影機各記一份。"""
import config


class Timer:
    """每台攝影機各自記：這段從第幾秒開始、上次看到是第幾秒。"""

    def __init__(self, gap=None):
        if gap is None:
            gap = config.GAP        # 隔多久沒看到算新的一段（config.py）
        self.gap = gap
        self.start = {}     # {"cam-01": 2.2}
        self.last = {}      # {"cam-01": 3.0}

    def update(self, camera, sec):
        # TODO 1：第一次看到這台，或和上次隔超過 gap 秒 → 新的一段
        if camera not in self.last or sec - self.start[camera] > self.gap:
            self.start[camera] = sec
        # TODO 2：記下這一次看到的秒數
        self.last[camera] = sec
        # TODO 3：已經持續幾秒
        return round(sec - self.start[camera], 1)
