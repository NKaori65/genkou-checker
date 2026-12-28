from docx import Document

from genkou_checker.docx_export import export_docx
from genkou_checker.finding import Finding, SEVERITY_FIX
from genkou_checker.rules.symbols import DASH, ELLIPSIS, check_symbols


def fixes(text):
    return [f.fix for f in check_symbols(text)]


def test_fix_defaults_to_empty():
    assert Finding(0, 1, SEVERITY_FIX, "ルール", "内容").fix == ""


def test_odd_ellipsis_fix_adds_one():
    assert fixes(ELLIPSIS) == [ELLIPSIS * 2]
    assert fixes(ELLIPSIS * 3) == [ELLIPSIS * 4]


def test_odd_dash_fix_adds_one():
    assert fixes(DASH) == [DASH * 2]


def test_dash_lookalike_fix_is_the_dash():
    assert fixes("\u2014") == [DASH]


def test_exclamation_space_fix_adds_a_full_width_space():
    assert fixes("あ！い") == ["！\u3000"]
    assert fixes("あ？い") == ["？\u3000"]


def test_half_width_mark_fix_is_the_full_width_mark():
    assert fixes("あ!") == ["！"]
    assert fixes("あ?") == ["？"]


def test_comment_has_the_fix_on_the_second_line(tmp_path):
    path = tmp_path / "out.docx"
    findings = [Finding(0, 1, SEVERITY_FIX, "記号の使い方", "A", "B")]
    export_docx("あ", findings, path)
    comments = Document(path).comments
    assert [c.text for c in comments] == ["【修正推奨】記号の使い方：A\n→B"]


def test_comment_without_a_fix_has_one_line(tmp_path):
    path = tmp_path / "out.docx"
    findings = [Finding(0, 1, SEVERITY_FIX, "記号の使い方", "A")]
    export_docx("あ", findings, path)
    assert [c.text for c in Document(path).comments] == ["【修正推奨】記号の使い方：A"]