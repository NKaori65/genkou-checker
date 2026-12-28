import pytest
from docx import Document

from genkou_checker.session import Card, CheckerSession
from genkou_checker.wordlists import WordListError


def make_session():
    return CheckerSession(lambda: ([["ください", "下さい"]], [], []))


def test_cannot_export_before_check():
    assert make_session().can_export is False


def test_empty_text_asks_for_a_paste():
    session = make_session()
    assert session.check("") == "原稿を貼り付けてください。"
    assert session.check("  \n　") == "原稿を貼り付けてください。"
    assert session.can_export is False


def test_check_enables_export():
    session = make_session()
    assert session.check("あ") == ""
    assert session.can_export is True


def test_editing_after_check_invalidates_the_result():
    session = make_session()
    session.check("あ")
    assert session.text_changed("あい") == "もう一度点検してください。"
    assert session.can_export is False
    assert session.summary() == ""


def test_unchanged_text_keeps_the_result():
    session = make_session()
    session.check("あ")
    assert session.text_changed("あ") == ""
    assert session.can_export is True


def test_text_change_before_check_does_nothing():
    assert make_session().text_changed("あ") == ""


def test_unreadable_wordlist_is_reported_and_blocks_the_check():
    def broken():
        raise WordListError("variants.json：ファイルがありません。")

    session = CheckerSession(broken)
    assert session.check("あ") == "variants.json：ファイルがありません。"
    assert session.can_export is False


def test_export_before_check_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        make_session().export(tmp_path / "out.docx")


def test_export_writes_the_checked_text(tmp_path):
    session = make_session()
    session.check("「あ")
    path = tmp_path / "out.docx"
    session.export(path)
    document = Document(path)
    assert [p.text for p in document.paragraphs] == ["「あ"]
    assert len(document.comments) == 1


def test_summary_shows_the_counts():
    session = make_session()
    session.check("「あ！い")
    assert session.summary() == (
        "文字数：4　行数：1\n"
        "【修正推奨】1件　【ご確認】1件\n"
        "　括弧の対応：1件\n"
        "　記号の使い方：1件\n"
        "　スペースの使い方：0件\n"
        "　表記ゆれ：0件\n"
        "　助詞の重なり：0件\n"
        "　同じ語の連続：0件\n"
        "　二重表現：0件\n"
        "　ひらく漢字：0件"
    )


def test_summary_is_empty_before_check():
    assert make_session().summary() == ""


def make_redundant_session():
    return CheckerSession(lambda: ([], [], [{"word": "まず最初", "fix": "最初"}]))


def test_rows_are_empty_before_check():
    assert make_session().rows() == []


def test_rows_show_severity_surface_and_fix():
    session = make_redundant_session()
    session.check("まず最初")
    assert session.rows() == [("修正推奨", "まず最初", "最初")]


def test_rows_name_the_invisible_characters():
    session = make_session()
    session.check("私は 帰る")
    assert session.rows() == [("修正推奨", "[半角空白]", "削除")]


def test_span_returns_the_position():
    session = make_redundant_session()
    session.check("あ、まず最初")
    assert session.span(0) == (2, 6)


def test_card_views_are_empty_before_check():
    session = make_session()
    assert session.cards() == []
    assert session.marks() == []
    assert session.counts() == (0, 0, 0)
    assert session.footer() == ""


def test_cards_show_rule_surface_fix_and_message():
    session = make_redundant_session()
    session.check("まず最初")
    assert session.cards() == [
        Card("修正推奨", "二重表現", "まず最初", "最初", "「まず最初」は二重表現です")
    ]


def test_marks_show_position_and_severity():
    session = make_redundant_session()
    session.check("あ、まず最初")
    assert session.marks() == [(2, 6, "修正推奨")]


def test_counts_show_total_fix_and_confirm():
    session = make_session()
    session.check("「あ！い")
    assert session.counts() == (2, 1, 1)


def test_footer_shows_only_the_found_rules():
    session = make_session()
    session.check("「あ！い")
    assert session.footer() == "文字数：4　行数：1　括弧の対応1　記号の使い方1"


def make_mixed_session():
    return CheckerSession(lambda: ([["ください", "下さい"]], [], []))


def test_mixed_findings_become_one_card():
    session = make_mixed_session()
    session.check("ください下さいください")
    assert [(c.rule, c.fix) for c in session.cards()] == [("表記ゆれ", "")]
    assert session.counts() == (1, 0, 1)
    assert session.footer() == "文字数：11　行数：1　表記ゆれ1"
    assert len(session.marks()) == 3


def test_span_moves_to_the_next_place_of_the_card():
    session = make_mixed_session()
    session.check("ください下さい")
    assert [session.span(0) for _ in range(3)] == [(0, 4), (4, 7), (0, 4)]


def test_unchanged_text_matches_the_source(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("あ", encoding="utf-8")
    session = make_session()
    session.check("あ")
    assert session.matches(path) is True


def test_rewritten_text_does_not_match_the_source(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("あ", encoding="utf-8")
    session = make_session()
    session.check("い")
    assert session.matches(path) is False


def test_missing_source_does_not_match(tmp_path):
    session = make_session()
    session.check("あ")
    assert session.matches(tmp_path / "none.docx") is False


def test_check_skips_the_ignored_words():
    session = CheckerSession(lambda: ([], [], []), lambda: (["あ！い"], []))
    session.check("「あ！い")
    assert session.marks() == [(0, 1, "ご確認")]


def test_check_skips_the_disabled_rules():
    session = CheckerSession(lambda: ([], [], []), lambda: ([], ["記号の使い方"]))
    session.check("「あ！い")
    assert session.footer() == "文字数：4　行数：1　括弧の対応1"


def test_changing_options_invalidates_the_result():
    session = make_session()
    assert session.options_changed() == ""
    session.check("あ")
    assert session.options_changed() == "もう一度点検してください。"
    assert session.can_export is False
