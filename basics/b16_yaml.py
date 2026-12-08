"""basics 16：YAML 設定檔：讀、改一個數字、存成新檔（4-4 改 track_buffer 就是這樣）

    yaml.safe_load(檔案)      YAML → Python 的 dict
    yaml.safe_dump(dict, 檔案) dict → YAML
執行（在 repo 根目錄）：
    python basics/b16_yaml.py
"""
from pathlib import Path

import ultralytics
import yaml

path = Path(ultralytics.__file__).parent / "cfg" / "trackers" / "bytetrack.yaml"
print("ultralytics 內建的追蹤設定：", path.name)
for line in path.read_text().splitlines():
    if line and not line.startswith("#"):
        print("  ", line.split("#")[0].rstrip())

cfg = yaml.safe_load(open(path))
print("\n讀進來是 dict：", type(cfg).__name__, "；track_buffer =", cfg["track_buffer"])

cfg["track_buffer"] = 10
out = Path("story/my/basics_bytetrack.yaml")
yaml.safe_dump(cfg, open(out, "w"))
print("改成 10，存成", out, "→ model.track(…, tracker=這個檔) 就會用新的")
