from genkou_checker.checker import run_check
from genkou_checker.finding import SEVERITY_CONFIRM, SEVERITY_FIX

WORDS = [{"word": "出来る", "hiragana": "できる"}]
TEXT = "「あ！い出来るとできる"


def test_result_has_the_counts():
    result = run_check("あ い\nう　え", [], [])
    assert result.char_count == 4
    assert result.line_count == 2
    assert [f.rule for f in result.findings] == ["スペースの使い方", "スペースの使い方"]


def test_all_rules_are_run():
    result = run_check(TEXT, [], WORDS)
    assert [f.rule for f in result.findings] == [
        "括弧の対応",
        "記号の使い方",
        "ひらく漢字",
        "ひらく漢字",
    ]


def test_findings_are_sorted_by_position():
    result = run_check(TEXT, [], WORDS)
    assert [f.start for f in result.findings] == [0, 2, 4, 8]


def test_variants_are_checked():
    result = run_check("ください下さい", [["ください", "下さい"]], [])
    assert [f.rule for f in result.findings] == ["表記ゆれ", "表記ゆれ"]


def test_count_by_severity():
    result = run_check(TEXT, [], WORDS)
    assert result.count_by_severity(SEVERITY_FIX) == 1
    assert result.count_by_severity(SEVERITY_CONFIRM) == 3


def test_count_by_rule():
    result = run_check(TEXT, [], WORDS)
    assert result.count_by_rule() == {
        "括弧の対応": 1,
        "記号の使い方": 1,
        "ひらく漢字": 2,
    }


def test_empty_text():
    result = run_check("", [], [])
    assert result.findings == []
    assert result.char_count == 0
    assert result.line_count == 0


def test_redundant_words_are_checked():
    words = [{"word": "まず最初", "fix": "最初"}]
    result = run_check("まず最初", [], [], words)
    assert [f.rule for f in result.findings] == ["二重表現"]


def test_hiragana_word_inside_another_word_is_ignored():
    words = [{"word": "何", "hiragana": "なに"}]
    assert run_check("幾何学", [], words).findings == []


def test_variant_inside_another_word_is_ignored():
    assert run_check("仕事のこと", [["事", "こと"]], []).findings == []


def test_hiragana_finding_replaces_the_variant_finding():
    words = [{"word": "下さい", "hiragana": "ください"}]
    result = run_check("下さいとください", [["ください", "下さい"]], words)
    assert [f.rule for f in result.findings] == ["ひらく漢字", "ひらく漢字"]


def test_disabled_rule_is_not_checked():
    result = run_check(TEXT, [], WORDS, disabled_rules=["ひらく漢字"])
    assert [f.rule for f in result.findings] == [
        "括弧の対応",
        "記号の使い方",
        "表記ゆれ",
        "表記ゆれ",
    ]


def test_disabling_hiragana_brings_back_the_variant_finding():
    words = [{"word": "下さい", "hiragana": "ください"}]
    groups = [["ください", "下さい"]]
    result = run_check(
        "下さいとください", groups, words, disabled_rules=["ひらく漢字"]
    )
    assert [f.rule for f in result.findings] == ["表記ゆれ", "表記ゆれ"]


def test_finding_inside_an_ignored_word_is_hidden():
    result = run_check("「あ！い", [], [], ignored_words=["あ！い"])
    assert [f.rule for f in result.findings] == ["括弧の対応"]


def test_finding_wider_than_an_ignored_word_remains():
    words = [{"word": "まず最初", "fix": "最初"}]
    result = run_check("まず最初", [], [], words, ignored_words=["最初"])
    assert [f.rule for f in result.findings] == ["二重表現"]


def test_ignored_word_is_not_counted_as_mixed():
    groups = [["ください", "下さい"]]
    result = run_check(
        "下さい商店にきてください", groups, [], ignored_words=["下さい商店"]
    )
    assert result.findings == []
