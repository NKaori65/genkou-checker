import os
from pathlib import Path


def default_name(source, now):
    if source and Path(source).suffix.lower() == ".docx":
        return f"kousei_{Path(source).stem}.docx"
    return f"校正データ_{now:%Y%m%d_%H%M}.docx"


def is_source(path, source):
    if not source:
        return False
    return _key(path) == _key(source)


def _key(path):
    return os.path.normcase(str(Path(path).resolve()))