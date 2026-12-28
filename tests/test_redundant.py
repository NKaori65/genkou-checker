from genkou_checker.finding import SEVERITY_FIX, Finding
from genkou_checker.rules.redundant import RULE_NAME, check_redundant

WORDS = [
    {"word": "頭痛が痛", "fix": "頭が痛い"},
    {"word": "まず最初", "fix": "最初"},
]


def make_finding(start, end, word):
    return Finding(start, end, SEVERITY_FIX, RULE_NAME, f"「{word}」は二重表現です")


def test_二重表現を指摘する():
    assert check_redundant("朝から頭痛が痛い。", WORDS) == [make_finding(3, 7, "頭痛が痛")]


def test_修正案を持つ():
    assert check_redundant("頭痛が痛い", WORDS)[0].fix == "頭が痛い"


def test_同じ語が2回出たら2件指摘する():
    assert check_redundant("まず最初、まず最初", WORDS) == [
        make_finding(0, 4, "まず最初"),
        make_finding(5, 9, "まず最初"),
    ]


def test_違う語はそれぞれ指摘する():
    findings = check_redundant("まず最初に頭痛が痛い", WORDS)
    assert sorted(f.start for f in findings) == [0, 5]


def test_二重表現がなければ指摘しない():
    assert check_redundant("最初から頭が痛い。", WORDS) == []


def test_語のリストが空なら指摘しない():
    assert check_redundant("頭痛が痛い", []) == []