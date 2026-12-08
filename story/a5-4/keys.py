"""Action 5-4：每台攝影機一把自己的鑰匙（不要全部共用 dev-device）。

真的上線：這個檔不要放進 git（像 ESP32 的 secrets.h）；外洩了只要換那一台的鑰匙。
"""
KEYS = {
    "cam-01": "k-cam01-7f3a",
    "cam-02": "k-cam02-91c4",
    "room-a": "k-rooma-2b8e",
}
