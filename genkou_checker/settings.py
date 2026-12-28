import json
from pathlib import Path

DEFAULT_PATH = Path.home() / ".genkou_checker.json"
DARK = "dark"
LIGHT = "light"
DEFAULT_AUTHOR = "校正"


def load_mode(path=DEFAULT_PATH):
    mode = _load(path).get("mode")
    return mode if mode in (DARK, LIGHT) else DARK


def save_mode(mode, path=DEFAULT_PATH):
    _save("mode", mode, path)


def other_mode(mode):
    return LIGHT if mode == DARK else DARK


def load_author(path=DEFAULT_PATH):
    author = _load(path).get("author")
    return author if isinstance(author, str) else ""


def save_author(author, path=DEFAULT_PATH):
    _save("author", author.strip(), path)


def author_or_default(author):
    return author.strip() or DEFAULT_AUTHOR


def load_ignored_words(path=DEFAULT_PATH):
    return _load_list("ignored_words", path)


def save_ignored_words(words, path=DEFAULT_PATH):
    cleaned = [word.strip() for word in words if word.strip()]
    _save("ignored_words", list(dict.fromkeys(cleaned)), path)


def load_disabled_rules(path=DEFAULT_PATH):
    return _load_list("disabled_rules", path)


def save_disabled_rules(rules, path=DEFAULT_PATH):
    _save("disabled_rules", list(rules), path)


def _load_list(key, path):
    values = _load(path).get(key)
    if not isinstance(values, list):
        return []
    return [v for v in values if isinstance(v, str) and v]


def _load(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _save(key, value, path):
    data = _load(path)
    data[key] = value
    try:
        Path(path).write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass
