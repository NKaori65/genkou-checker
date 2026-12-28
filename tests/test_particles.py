from genkou_checker.finding import SEVERITY_FIX
from genkou_checker.morph import Token
from genkou_checker.rules.particles import check_particles

PARTICLE = ("助詞", "格助詞")
NOUN = ("名詞", "普通名詞")


def token(surface, start, pos=PARTICLE):
    return Token(surface, start, start + len(surface), pos, surface, surface)


def test_same_particle_twice_in_a_row_is_reported():
    findings = check_particles([token("を", 1), token("を", 2)])
    assert len(findings) == 1
    finding = findings[0]
    assert (finding.start, finding.end) == (1, 3)
    assert finding.severity == SEVERITY_FIX
    assert finding.rule == "助詞の重なり"
    assert finding.message == "助詞『を』が重なっています。"
    assert finding.fix == "を"


def test_different_particles_are_not_reported():
    assert check_particles([token("が", 1), token("を", 2)]) == []


def test_same_particle_with_a_gap_is_not_reported():
    assert check_particles([token("を", 1), token("を", 3)]) == []


def test_repeated_noun_is_not_reported():
    assert check_particles([token("もも", 0, NOUN), token("もも", 2, NOUN)]) == []


def test_run_of_three_is_one_finding():
    findings = check_particles([token("を", 0), token("を", 1), token("を", 2)])
    assert [(f.start, f.end) for f in findings] == [(0, 3)]


def test_two_separate_runs_are_two_findings():
    tokens = [token("を", 0), token("を", 1), token("が", 2), token("が", 3), token("が", 4)]
    findings = check_particles(tokens)
    assert [(f.start, f.end, f.fix) for f in findings] == [(0, 2, "を"), (2, 5, "が")]


def test_empty_tokens_have_no_findings():
    assert check_particles([]) == []