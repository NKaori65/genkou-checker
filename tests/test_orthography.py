from genkou_checker.finding import SEVERITY_CONFIRM
from genkou_checker.morph import Token
from genkou_checker.rules.orthography import check_orthography

WORD = ("動詞", "非自立可能")


def token(surface, start, normalized="下さる", reading="クダサイ", pos=WORD):
    return Token(surface, start, start + len(surface), pos, normalized, reading)


def positions(tokens):
    return [(f.start, f.end) for f in check_orthography(tokens)]


def test_same_surface_has_no_findings():
    tokens = [token("ください", 0), token("ください", 5)]
    assert check_orthography(tokens) == []


def test_mixed_surfaces_are_reported_at_every_occurrence():
    tokens = [token("ください", 0), token("下さい", 5), token("ください", 9)]
    findings = check_orthography(tokens)
    assert [(f.start, f.end) for f in findings] == [(0, 4), (5, 8), (9, 13)]
    assert {f.severity for f in findings} == {SEVERITY_CONFIRM}
    assert findings[0].message == (
        "「ください」2件、「下さい」1件です。統一する場合は、多い方の「ください」が候補です。"
    )


def test_different_readings_are_not_grouped():
    tokens = [token("行く", 0, "行く", "イク"), token("行っ", 3, "行く", "イッ")]
    assert check_orthography(tokens) == []


def test_punctuation_is_ignored():
    symbol = ("補助記号", "句点")
    tokens = [token("。", 0, "。", "。", symbol), token("｡", 1, "。", "。", symbol)]
    assert check_orthography(tokens) == []


def test_minority_surface_gets_the_majority_as_the_fix():
    tokens = [token("ください", 0), token("下さい", 5), token("ください", 9)]
    findings = check_orthography(tokens)
    assert [f.fix for f in findings] == ["", "ください", ""]


def test_tie_has_no_fix():
    tokens = [token("ください", 0), token("下さい", 5)]
    assert [f.fix for f in check_orthography(tokens)] == ["", ""]


def test_groups_are_checked_independently():
    noun = ("名詞", "普通名詞")
    tokens = [
        token("ください", 0),
        token("下さい", 5),
        token("全て", 9, "全て", "スベテ", noun),
        token("すべて", 12, "全て", "スベテ", noun),
        token("一人", 16, "一人", "ヒトリ", noun),
    ]
    assert positions(tokens) == [(0, 4), (5, 8), (9, 11), (12, 15)]


def test_empty_tokens_have_no_findings():
    assert check_orthography([]) == []