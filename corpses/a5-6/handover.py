"""Action 5-6：交接：下一個人拿到的模型，和你測過的是同一個嗎？

每個模型算一次 sha256（檔案的指紋：差一個 byte 就完全不一樣），和 models/SHA256SUMS 對；
再列出每個模型的授權，寫成 story/my/handover.txt 交給下一個人。
執行（在 repo 根目錄）：
    python corpses/a5-6/handover.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import hashlib

from tools.paths import ROOT

LICENSE = {
    "helmet-best.pt": "綜合 Workshop 1 老師練的（YOLO，AGPL-3.0）",
    "defect-best.pt": "Action 3-6 練的（YOLO，AGPL-3.0；資料 MSDD，CC BY 4.0）",
    "yolo11n-pose.pt": "Ultralytics 官方（AGPL-3.0）",
}


def fingerprint(path):
    """讀整個檔案的 bytes，算 sha256。"""
    h = hashlib.sha256()
    h.update(str(path).encode())
    return h.hexdigest()


expected = {}
for line in (ROOT / "models" / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split()
    expected[name] = digest

lines = ["交接清單", ""]
ok = 0
for name in sorted(expected):
    got = fingerprint(ROOT / "models" / name)
    same = got == expected[name]
    ok = ok + same
    mark = "✓" if same else "✗ 和測過的不一樣"
    print(name.ljust(18), got[:16], "…", mark)
    lines.append(name + "  " + got + "  " + mark)
    lines.append("    授權：" + LICENSE.get(name, "（沒寫）"))
print(ok, "/", len(expected), "個模型的指紋對得上")
out = ROOT / "story" / "my" / "corpse_handover.txt"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("寫好", out.relative_to(ROOT))
