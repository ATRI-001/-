import json, os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "config.json"

FONT_LIMITS = {
    "main":  (8,  18,  "主界面文字（标签、导航等）"),
    "mid":   (10, 20,  "副标题、提示文字"),
    "large": (18, 40,  "题目显示（中文/日语大字）"),
    "btn":   (10, 22,  "按钮文字（ABCD、确认等）"),
    "title": (12, 24,  "页面标题"),
    "entry": (10, 22,  "输入框文字"),
}
DEFAULT_FONTS = {"main": 11, "mid": 13, "large": 26, "btn": 14, "title": 18, "entry": 16}


def load():
    cfg = {"fonts": DEFAULT_FONTS.copy()}
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                raw = json.load(f)
            if "fonts" in raw:
                cfg["fonts"].update(raw["fonts"])
            cfg["data_file"] = raw.get("data_file", "")
        except Exception:
            pass
    return cfg


def resolve_data_path(rel_or_abs):
    p = Path(rel_or_abs)
    if not p.is_absolute():
        p = (BASE_DIR / p).resolve()
    return p


def save(data_path=None, fonts=None):
    existing = {}
    if CONFIG_FILE.exists():
        try:
            existing = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    if data_path:
        try:
            rel = os.path.relpath(data_path, BASE_DIR)
        except ValueError:
            rel = str(data_path)
        existing["data_file"] = rel
    if fonts:
        existing["fonts"] = fonts
    CONFIG_FILE.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
