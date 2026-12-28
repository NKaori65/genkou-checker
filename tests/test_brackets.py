from genkou_checker.finding import Finding, SEVERITY_CONFIRM
from genkou_checker.rules.brackets import check_brackets


def positions(text):
    return [(f.start, f.end) for f in check_brackets(text)]


def test_matched_brackets_have_no_findings():
    assert check_brackets("「あ」") == []


def test_unclosed_bracket_is_reported_for_confirmation():
    assert check_brackets("「あ") == [
        Finding(
            0,
            1,
            SEVERITY_CONFIRM,
            "括弧の対応",
            "「 が閉じられていません。直す場合は、閉じ括弧を足す形が候補です。",
        )
    ]


def test_unmatched_closer_is_reported_at_the_closer():
    assert positions("あ」") == [(1, 2)]


def test_mismatched_closer_is_reported_once():
    assert positions("「あ）") == [(2, 3)]


def test_nested_brackets_of_different_kinds_are_allowed():
    assert check_brackets("「あ『い』う」") == []


def test_nested_brackets_of_the_same_kind_are_reported_at_the_inner_opener():
    findings = check_brackets("「あ「い」う」")
    assert [(f.start, f.end, f.severity) for f in findings] == [(2, 3, SEVERITY_CONFIRM)]


def test_nested_parentheses_of_the_same_kind_are_reported():
    assert positions("（あ（い）う）") == [(2, 3)]


def test_brackets_do_not_span_lines():
    assert positions("「あ\nい」") == [(0, 1), (4, 5)]


def test_half_width_brackets_are_reported_for_confirmation():
    findings = check_brackets("(あ)")
    assert [(f.start, f.end, f.severity) for f in findings] == [
        (0, 1, SEVERITY_CONFIRM),
        (2, 3, SEVERITY_CONFIRM),
    ]


def test_every_bracket_finding_is_for_confirmation():
    findings = check_brackets("「あ）\n」\n（あ")
    assert findings
    assert {f.severity for f in findings} == {SEVERITY_CONFIRM}


def test_empty_text_has_no_findings():
    assert check_brackets("") == []