from genkou_checker.finding import Finding, SEVERITY_FIX
from genkou_checker.rules.symbols import DASH, ELLIPSIS, check_symbols

EM_DASH = "\u2014"
BOX_LINE = "\u2500"


def positions(text):
    return [(f.start, f.end) for f in check_symbols(text)]


def test_even_ellipsis_has_no_findings():
    assert positions(ELLIPSIS * 2) == []
    assert positions(ELLIPSIS * 4) == []


def test_single_ellipsis_is_reported():
    assert check_symbols(ELLIPSIS) == [
        Finding(0, 1, SEVERITY_FIX, "記号の使い方", ELLIPSIS + " は2個単位にしてください。")
    ]


def test_three_ellipses_are_reported_as_one_run():
    assert positions("あ" + ELLIPSIS * 3 + "い") == [(1, 4)]


def test_even_dash_has_no_findings():
    assert positions(DASH * 2) == []
    assert positions(DASH * 4) == []


def test_single_dash_is_reported():
    assert positions(DASH) == [(0, 1)]


def test_three_dashes_are_reported_as_one_run():
    assert positions(DASH * 3) == [(0, 3)]


def test_dash_lookalikes_are_reported_one_by_one():
    assert positions(EM_DASH * 2) == [(0, 1), (1, 2)]
    assert positions(BOX_LINE) == [(0, 1)]


def test_long_vowel_mark_is_ignored():
    assert positions("あーい") == []


def test_exclamation_without_space_is_reported():
    assert positions("あ！い") == [(1, 2)]


def test_exclamation_followed_by_space_is_ok():
    assert positions("あ！\u3000い") == []


def test_exclamation_before_closing_bracket_is_ok():
    assert positions("「あ！」") == []


def test_repeated_exclamation_is_ok():
    assert positions("あ！！") == []


def test_exclamation_then_question_is_reported_at_the_last_mark():
    assert positions("あ！？い") == [(2, 3)]


def test_exclamation_at_the_end_of_a_line_is_ok():
    assert positions("あ！") == []
    assert positions("あ！\nい") == []


def test_half_width_marks_are_reported():
    assert positions("あ!い") == [(1, 2)]
    assert positions("あ?い") == [(1, 2)]


def test_empty_text_has_no_findings():
    assert positions("") == []