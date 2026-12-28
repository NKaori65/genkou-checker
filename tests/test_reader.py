import pytest
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from genkou_checker.reader import FileReadError, load_text

RUBY = (
    f"<w:r {nsdecls('w')}><w:ruby>"
    "<w:rt><w:r><w:t>かんじ</w:t></w:r></w:rt>"
    "<w:rubyBase><w:r><w:t>漢字</w:t></w:r></w:rubyBase>"
    "</w:ruby></w:r>"
)


def write(tmp_path, name, data):
    path = tmp_path / name
    path.write_bytes(data)
    return path


def test_utf8のtxtを読む(tmp_path):
    path = write(tmp_path, "a.txt", "あい\nうえ".encode("utf-8"))
    assert load_text(path) == "あい\nうえ"


def test_BOMつきのutf8は先頭の印を除く(tmp_path):
    path = write(tmp_path, "a.txt", "あい".encode("utf-8-sig"))
    assert load_text(path) == "あい"


def test_shift_jisのtxtを読む(tmp_path):
    path = write(tmp_path, "a.txt", "原稿①".encode("cp932"))
    assert load_text(path) == "原稿①"


def test_改行コードをそろえる(tmp_path):
    path = write(tmp_path, "a.txt", "あ\r\nい\rう".encode("utf-8"))
    assert load_text(path) == "あ\nい\nう"


def test_大文字の拡張子も読む(tmp_path):
    path = write(tmp_path, "a.TXT", "あ".encode("utf-8"))
    assert load_text(path) == "あ"


def test_どちらの文字コードでもなければエラー(tmp_path):
    path = write(tmp_path, "a.txt", b"\x81\x20")
    with pytest.raises(FileReadError) as error:
        load_text(path)
    assert "a.txt" in str(error.value)


def test_docxは段落を改行でつなぐ(tmp_path):
    document = Document()
    for line in ["あ", "", "い"]:
        document.add_paragraph(line)
    path = tmp_path / "a.docx"
    document.save(path)
    assert load_text(path) == "あ\n\nい"


def test_docxのルビは親文字だけを読む(tmp_path):
    document = Document()
    paragraph = document.add_paragraph("この")
    paragraph._p.append(parse_xml(RUBY))
    path = tmp_path / "a.docx"
    document.save(path)
    assert load_text(path) == "この漢字"


def test_壊れたdocxはエラー(tmp_path):
    path = write(tmp_path, "a.docx", b"abc")
    with pytest.raises(FileReadError):
        load_text(path)


def test_対応していない拡張子はエラー(tmp_path):
    path = write(tmp_path, "a.pdf", b"abc")
    with pytest.raises(FileReadError):
        load_text(path)


def test_ファイルがなければエラー(tmp_path):
    with pytest.raises(FileReadError):
        load_text(tmp_path / "a.txt")