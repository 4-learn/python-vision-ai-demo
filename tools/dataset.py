"""黑盒子：瑕疵資料集（Action 3）。

    download()          第一次用：下載到 data/msdd/（約 93 MB，1495 張）；已經有了就跳過
    ok_ng(split)        某一份（train／val／test）的照片：回傳 (OK 的路徑, NG 的路徑)
    yaml_path()         YOLO 訓練要的 data.yaml

資料：MSDD 金屬表面瑕疵（Roboflow Universe，msdd-prompt-learning v9，CC BY 4.0）
      清理版：huggingface.co/datasets/rltjr/metal-surface-defect-v1（CC BY 4.0）
      圓形金屬加工零件，512×512；6 種瑕疵：Dark Spot、Fold、Oxidation、Porosity、Scratch、Stain
      label 是空的＝這張沒有瑕疵（OK）
"""
from pathlib import Path

from tools.paths import ROOT

DATA = ROOT / "data" / "msdd"
NAMES = ["Dark Spot", "Fold", "Oxidation", "Porosity", "Scratch", "Stain"]


def download():
    if (DATA / "images" / "train").exists():
        return DATA
    from huggingface_hub import snapshot_download
    print("[dataset] 下載 MSDD（約 93 MB，第一次要幾分鐘）…")
    snapshot_download("rltjr/metal-surface-defect-v1", repo_type="dataset", local_dir=str(DATA))
    return DATA


def label_of(image_path):
    p = Path(image_path)
    return DATA / "labels" / p.parent.name / (p.stem + ".txt")


def ok_ng(split):
    ok = []
    ng = []
    for p in sorted((DATA / "images" / split).glob("*.jpg")):
        if label_of(p).read_text().strip():
            ng.append(p)
        else:
            ok.append(p)
    return ok, ng


def yaml_path():
    """YOLO 要絕對路徑：每台電腦都寫一份自己的 data.yaml。"""
    y = DATA / "data_local.yaml"
    y.write_text("path: " + str(DATA) + "\ntrain: images/train\nval: images/val\ntest: images/test\n"
                 "names: " + str(NAMES) + "\n")
    return y
