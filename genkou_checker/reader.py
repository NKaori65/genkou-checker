from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

ENCODINGS = ("utf-8-sig", "cp932")
SKIPPED_TAGS = (qn("w:rt"), qn("w:moveFrom"), qn("w:txbxContent"))
BREAKS = {qn("w:tab"): "\t", qn("w:br"): "\n", qn("w:cr"): "\n"}


class FileReadError(Exception):
    pass


def load_text(path):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return _load_txt(path)
    if suffix == ".docx":
        return _load_docx(path)
    raise _error(path, ".txtか.docxのファイルを選んでください。")


def _load_txt(path):
    try:
        data = path.read_bytes()
    except OSError:
        raise _error(path, "ファイルを読めません。")
    for encoding in ENCODINGS:
        try:
            text = data.decode(encoding)
        except UnicodeDecodeError:
            continue
        return text.replace("\r\n", "\n").replace("\r", "\n")
    raise _error(path, "文字コードがUTF-8でもShift_JISでもありません。")


def _load_docx(path):
    try:
        document = Document(path)
    except Exception:
        raise _error(path, "Wordのファイルを読めません。")
    return "\n".join(paragraph_text(p) for p in document.paragraphs)


def paragraph_text(paragraph):
    return "".join(text for _, text in text_elements(paragraph))


def text_elements(paragraph):
    for element in paragraph._p.iter(qn("w:t"), *BREAKS):
        if element.getparent().tag != qn("w:r"):
            continue
        if any(a.tag in SKIPPED_TAGS for a in element.iterancestors()):
            continue
        yield element, BREAKS.get(element.tag, element.text or "")


def _error(path, reason):
    return FileReadError(f"{path.name}：{reason}")