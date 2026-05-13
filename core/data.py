import openpyxl
from pathlib import Path
import core.config as config

DATA_DIR = config.BASE_DIR / "data"
DEFAULT_DATA = DATA_DIR / "词汇表.xlsx"
GROUP_SIZE = 10


def load_xlsx(path):
    wb = openpyxl.load_workbook(path)
    ws = wb.active
    words = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        kanji_kana, kana, chinese = (str(v) if v else "" for v in row[:3])
        jp, cn = kanji_kana.strip(), chinese.strip()
        if jp and cn:
            words.append({"jp": jp, "kana": kana.strip() if kana else "", "cn": cn})
    return words


def save_xlsx(path, words):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["日语（汉字+假名）", "假名（单独）", "中文意思"])
    for w in words:
        ws.append([w["jp"], w["kana"], w["cn"]])
    wb.save(path)


load_words = load_xlsx
save_words = save_xlsx


def has_kanji(text):
    for ch in text:
        if '\u4e00' <= ch <= '\u9fff' or '\u3400' <= ch <= '\u4dbf':
            return True
    return False


def try_load_all():
    path = config.resolve_data_path(config.load().get("data_file", ""))
    if not path.exists():
        path = DEFAULT_DATA
    if not path.exists():
        return [], []
    words = load_words(path)
    groups = [words[i:i + GROUP_SIZE] for i in range(0, len(words), GROUP_SIZE)]
    return words, groups


def import_file(src_path):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    existing = []
    if DEFAULT_DATA.exists():
        existing = load_xlsx(DEFAULT_DATA)

    incoming = load_xlsx(src_path)

    seen = {(w["jp"], w["kana"]) for w in existing}
    merged = existing[:]
    for w in incoming:
        key = (w["jp"], w["kana"])
        if key not in seen:
            seen.add(key)
            merged.append(w)

    save_xlsx(DEFAULT_DATA, merged)
    groups = [merged[i:i + GROUP_SIZE] for i in range(0, len(merged), GROUP_SIZE)]
    return DEFAULT_DATA, merged, groups


def delete_data_file():
    path = config.resolve_data_path(config.load().get("data_file", ""))
    if not path.exists():
        path = DEFAULT_DATA
    if path.exists():
        path.unlink()
