import json
from pathlib import Path


class WordListError(Exception):
    pass


def load_variant_groups(path):
    data = _read_json(path)
    groups = data.get("groups") if isinstance(data, dict) else None
    if not isinstance(groups, list):
        raise _error(path, "「groups」の一覧がありません。")
    for group in groups:
        if not _is_string_list(group) or len(group) < 2:
            raise _error(path, "「groups」の各組は、2語以上の文字の一覧にしてください。")
    return groups


def load_hiragana_words(path):
    data = _read_json(path)
    words = data.get("words") if isinstance(data, dict) else None
    if not isinstance(words, list):
        raise _error(path, "「words」の一覧がありません。")
    for entry in words:
        _check_hiragana_entry(path, entry)
    return words


def load_juugen_words(path):
    data = _read_json(path)
    words = data.get("words") if isinstance(data, dict) else None
    if not isinstance(words, list):
        raise _error(path, "「words」の一覧がありません。")
    for entry in words:
        _check_juugen_entry(path, entry)
    return words


def _check_juugen_entry(path, entry):
    if not isinstance(entry, dict):
        raise _error(path, "「words」の各項目は、word と fix を持つ形にしてください。")
    for key in ("word", "fix"):
        if not isinstance(entry.get(key), str) or not entry[key]:
            raise _error(path, f"「{key}」がない項目があります。")


def _check_hiragana_entry(path, entry):
    if not isinstance(entry, dict):
        raise _error(path, "「words」の各項目は、word と hiragana を持つ形にしてください。")
    for key in ("word", "hiragana"):
        if not isinstance(entry.get(key), str) or not entry[key]:
            raise _error(path, f"「{key}」がない項目があります。")
    if "except_next" in entry and not _is_string_list(entry["except_next"]):
        raise _error(path, "「except_next」は文字の一覧にしてください。")


def _read_json(path):
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise _error(path, "ファイルがありません。")
    except (OSError, UnicodeDecodeError):
        raise _error(path, "ファイルを読めません。")
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise _error(path, f"JSONの書き方がまちがっています（{e.lineno}行目）。")


def _is_string_list(value):
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def _error(path, reason):
    return WordListError(f"{Path(path).name}：{reason}")