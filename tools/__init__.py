"""黑盒子工具箱：上課只要會「怎麼呼叫」，不用看裡面。

    cam       fake_cam 用：讀影片、送照片
    photo     server 用：bytes 變照片、存檔、統計
    detect    載模型、找沒戴安全帽的 head
    track     Timer：每台攝影機各自算「已經持續幾秒」（這個會打開來看）
    alert     做成舊平台的事件格式、送到 /events
"""
