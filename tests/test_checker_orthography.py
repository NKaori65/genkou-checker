from genkou_checker.checker import run_check


def variant_positions(text, groups=()):
    result = run_check(text, list(groups), [])
    return [(f.start, f.end) for f in result.findings if f.rule == "表記ゆれ"]


def test_library_finds_variants_without_a_word_list():
    assert variant_positions("ください。下さい。") == [(0, 4), (5, 8)]


def test_word_list_and_library_do_not_double_count():
    groups = [["ください", "下さい"]]
    assert variant_positions("ください。下さい。", groups) == [(0, 4), (5, 8)]


def test_inflected_forms_of_one_verb_are_not_variants():
    assert variant_positions("行く。行って。") == []


def test_library_finds_variants_of_a_noun():
    assert variant_positions("全てを見た。すべてを見た。") == [(0, 2), (6, 9)]