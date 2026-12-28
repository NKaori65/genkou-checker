from genkou_checker.finding import SEVERITY_FIX
from genkou_checker.morph import Token
from genkou_checker.rules.repeated import check_repeated

VERB = ("動詞", "一般")
AUX = ("助動詞", "*")
NOUN = ("名詞", "普通名詞")
PARTICLE = ("助詞", "格助詞")


def token(surface, start, pos=NOUN):
    return Token(surface, start, start + len(surface), pos, surface, surface)


def positions(tokens):
    return [(f.start, f.end) for f in check_repeated(tokens)]


def test_kanji_word_repeated_is_reported():
    tokens = [token("会議", 0), token("会議", 2)]
    findings = check_repeated(tokens)
    assert len(findings) == 1
    finding = findings[0]
    assert (finding.start, finding.end) == (0, 4)
    assert finding.severity == SEVERITY_FIX
    assert finding.rule == "同じ語の連続"
    assert finding.message == "『会議』が続けて2回出ています。"
    assert finding.fix == "会議"


def test_word_of_several_tokens_is_reported():
    tokens = [token("見", 0, VERB), token("た", 1, AUX), token("見", 2, VERB), token("た", 3, AUX)]
    findings = check_repeated(tokens)
    assert [(f.start, f.end, f.fix) for f in findings] == [(0, 4, "見た")]


def test_one_character_word_is_not_reported():
    assert check_repeated([token("人", 0), token("人", 1)]) == []


def test_hiragana_word_is_not_reported():
    assert check_repeated([token("ここ", 0), token("ここ", 2)]) == []


def test_repetition_mark_is_not_reported():
    assert check_repeated([token("人々", 0), token("人々", 2)]) == []


def test_particles_are_left_to_the_particle_rule():
    assert check_repeated([token("等", 0, PARTICLE), token("等", 1, PARTICLE)]) == []


def test_words_with_a_gap_are_not_reported():
    assert check_repeated([token("会議", 0), token("会議", 3)]) == []


def test_different_words_are_not_reported():
    assert check_repeated([token("会議", 0), token("会話", 2)]) == []


def test_repeated_three_times_is_reported_for_the_first_two():
    tokens = [token("会議", 0), token("会議", 2), token("会議", 4)]
    assert positions(tokens) == [(0, 4)]


def test_two_separate_repetitions_are_two_findings():
    tokens = [token("会議", 0), token("会議", 2), token("、", 4), token("学校", 5), token("学校", 7)]
    assert positions(tokens) == [(0, 4), (5, 9)]


def test_empty_tokens_have_no_findings():
    assert check_repeated([]) == []