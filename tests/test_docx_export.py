from docx import Document
from docx.enum.text import WD_COLOR_INDEX

from genkou_checker.docx_export import export_docx
from genkou_checker.finding import Finding, SEVERITY_CONFIRM, SEVERITY_FIX

PINK = "magenta"
BLUE = "cyan"


def export(tmp_path, text, findings):
    path = tmp_path / "out.docx"
    export_docx(text, findings, path)
    return Document(path)


def fills(document):
    result = []
    for paragraph in document.paragraphs:
        for run in paragraph.runs:
            if run.text:
                fill = run._r.xpath("./w:rPr/w:highlight/@w:val")
                result.append((run.text, fill[0] if fill else None))
    return result


def comment_texts(document):
    return [comment.text for comment in document.comments]


def test_paragraphs_follow_the_lines(tmp_path):
    document = export(tmp_path, "あ\n\nい", [])
    assert [p.text for p in document.paragraphs] == ["あ", "", "い"]


def test_text_without_findings_has_no_shading_and_no_comments(tmp_path):
    document = export(tmp_path, "あい", [])
    assert fills(document) == [("あい", None)]
    assert comment_texts(document) == []


def test_fix_finding_is_pink_with_a_comment(tmp_path):
    findings = [Finding(1, 2, SEVERITY_FIX, "括弧の対応", "「 が閉じられていません。")]
    document = export(tmp_path, "あいう", findings)
    assert fills(document) == [("あ", None), ("い", PINK), ("う", None)]
    assert comment_texts(document) == ["【修正推奨】括弧の対応：「 が閉じられていません。"]


def test_confirm_finding_is_blue_with_a_comment(tmp_path):
    findings = [Finding(1, 2, SEVERITY_CONFIRM, "表記ゆれ", "混在しています。")]
    document = export(tmp_path, "あいう", findings)
    assert fills(document) == [("あ", None), ("い", BLUE), ("う", None)]
    assert comment_texts(document) == ["【ご確認】表記ゆれ：混在しています。"]


def test_same_range_gets_one_comment_with_fix_first(tmp_path):
    findings = [
        Finding(0, 1, SEVERITY_CONFIRM, "表記ゆれ", "A"),
        Finding(0, 1, SEVERITY_FIX, "括弧の対応", "B"),
    ]
    document = export(tmp_path, "あ", findings)
    assert fills(document) == [("あ", PINK)]
    assert comment_texts(document) == ["【修正推奨】括弧の対応：B\n【ご確認】表記ゆれ：A"]


def test_merged_comment_keeps_each_fix(tmp_path):
    findings = [
        Finding(0, 1, SEVERITY_FIX, "二重表現", "A", "い"),
        Finding(0, 1, SEVERITY_CONFIRM, "ひらく漢字", "B", "う"),
    ]
    document = export(tmp_path, "あ", findings)
    assert comment_texts(document) == ["【修正推奨】二重表現：A\n→い\n【ご確認】ひらく漢字：B\n→う"]


def test_finding_split_into_several_runs_gets_one_comment(tmp_path):
    findings = [
        Finding(0, 3, SEVERITY_FIX, "記号の使い方", "A"),
        Finding(1, 2, SEVERITY_CONFIRM, "表記ゆれ", "B"),
    ]
    document = export(tmp_path, "あいう", findings)
    assert fills(document) == [("あ", PINK), ("い", PINK), ("う", PINK)]
    assert len(comment_texts(document)) == 2


def test_finding_on_the_second_line(tmp_path):
    findings = [Finding(2, 3, SEVERITY_CONFIRM, "表記ゆれ", "A")]
    document = export(tmp_path, "あ\nい", findings)
    assert fills(document) == [("あ", None), ("い", BLUE)]
    assert len(comment_texts(document)) == 1


def test_comment_author_is_the_default(tmp_path):
    findings = [Finding(0, 1, SEVERITY_FIX, "括弧の対応", "A")]
    document = export(tmp_path, "あ", findings)
    assert [c.author for c in document.comments] == ["校正"]


def test_mixed_findings_get_one_comment_and_all_markers(tmp_path):
    findings = [
        Finding(0, 1, SEVERITY_CONFIRM, "表記ゆれ", "混在しています。", ""),
        Finding(2, 3, SEVERITY_CONFIRM, "表記ゆれ", "混在しています。", "あ"),
    ]
    document = export(tmp_path, "あいう", findings)
    assert fills(document) == [("あ", BLUE), ("い", None), ("う", BLUE)]
    assert comment_texts(document) == [
        "【ご確認】表記ゆれ：混在しています。\n"
        "以下の該当箇所には、コメントを入れずにマーカーだけをつけています。"
    ]


def test_entered_author_is_used(tmp_path):
    findings = [Finding(0, 1, SEVERITY_FIX, "括弧の対応", "A")]
    path = tmp_path / "out.docx"
    export_docx("あ", findings, path, author="山田")
    assert [c.author for c in Document(path).comments] == ["山田"]


def make_source(tmp_path):
    document = Document()
    paragraph = document.add_paragraph()
    paragraph.add_run("あいう").bold = True
    marked = paragraph.add_run("えお")
    marked.font.highlight_color = WD_COLOR_INDEX.YELLOW
    document.add_comment(runs=marked, text="元のコメント", author="著者")
    path = tmp_path / "source.docx"
    document.save(path)
    return path


def append(tmp_path, findings):
    source = make_source(tmp_path)
    path = tmp_path / "out.docx"
    export_docx("あいうえお", findings, path, source=source)
    return Document(path)


def test_original_comment_is_kept_and_new_one_is_added(tmp_path):
    findings = [Finding(1, 2, SEVERITY_FIX, "括弧の対応", "A")]
    document = append(tmp_path, findings)
    assert [(c.author, c.text) for c in document.comments] == [
        ("著者", "元のコメント"),
        ("校正", "【修正推奨】括弧の対応：A"),
    ]


def test_only_the_found_part_is_marked_and_format_is_kept(tmp_path):
    findings = [Finding(1, 2, SEVERITY_FIX, "括弧の対応", "A")]
    document = append(tmp_path, findings)
    assert fills(document) == [("あ", None), ("い", PINK), ("う", None), ("えお", "yellow")]
    assert [run.bold for run in document.paragraphs[0].runs if run.text][:3] == [True] * 3


def test_original_highlight_color_is_not_changed(tmp_path):
    findings = [Finding(3, 4, SEVERITY_FIX, "括弧の対応", "A")]
    document = append(tmp_path, findings)
    assert [fill for _, fill in fills(document)] == [None, "yellow", "yellow"]
    assert len(document.comments) == 2


def test_source_file_is_not_changed(tmp_path):
    source = make_source(tmp_path)
    before = source.read_bytes()
    findings = [Finding(0, 1, SEVERITY_FIX, "括弧の対応", "A")]
    export_docx("あいうえお", findings, tmp_path / "out.docx", source=source)
    assert source.read_bytes() == before