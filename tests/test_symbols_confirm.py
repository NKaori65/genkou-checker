from genkou_checker.finding import SEVERITY_CONFIRM
from genkou_checker.rules.symbols import ELLIPSIS, check_symbols


def found(text):
    return [(f.start, f.end, f.severity, f.fix) for f in check_symbols(text)]


def test_period_before_closing_bracket_is_reported():
    assert found("「あ。」") == [(2, 3, SEVERITY_CONFIRM, "。を削除")]


def test_comma_before_double_closing_bracket_is_reported():
    assert found("『あ、』") == [(2, 3, SEVERITY_CONFIRM, "、を削除")]


def test_period_before_closing_parenthesis_is_not_reported():
    assert found("（あ。）") == []


def test_period_not_before_a_bracket_is_not_reported():
    assert found("「あ。い」") == []


def test_period_at_the_end_of_the_text_is_not_reported():
    assert found("あ。") == []


def test_repeated_middle_dots_are_reported_as_one_run():
    expected = [(1, 4, SEVERITY_CONFIRM, ELLIPSIS * 2)]
    assert found("あ・・・い") == expected


def test_two_middle_dots_are_reported():
    assert found("・・") == [(0, 2, SEVERITY_CONFIRM, ELLIPSIS * 2)]


def test_single_middle_dot_is_not_reported():
    assert found("あ・い") == []


def test_three_periods_are_reported():
    assert found("あ...") == [(1, 4, SEVERITY_CONFIRM, ELLIPSIS * 2)]


def test_two_periods_are_not_reported():
    assert found("あ..") == []