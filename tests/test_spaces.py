from genkou_checker.finding import Finding, SEVERITY_FIX
from genkou_checker.rules.spaces import check_spaces


def positions(text):
    return [(f.start, f.end) for f in check_spaces(text)]


def test_日本語の間の半角の空白を指摘する():
    assert positions("私は 帰る") == [(2, 3)]


def test_英単語の間の半角の空白は指摘しない():
    assert positions("New York") == []


def test_文の途中の全角の空白を指摘する():
    assert positions("私は　帰る") == [(2, 3)]


def test_感嘆符の直後の全角の空白は指摘しない():
    assert positions("え！　本当？　うん") == []


def test_行頭の全角1個の字下げは指摘しない():
    assert positions("　朝だ。") == []


def test_行頭の半角の空白を指摘する():
    assert positions(" 朝だ。") == [(0, 1)]


def test_行末の空白をまとめて指摘する():
    assert positions("朝だ。 　") == [(3, 5)]


def test_タブを指摘する():
    assert positions("朝\tだ") == [(1, 2)]


def test_2行目の位置は全体の先頭から数える():
    assert positions("あ\nい ") == [(3, 4)]


def test_指摘の内容():
    findings = check_spaces("私は 帰る")
    assert findings == [
        Finding(2, 3, SEVERITY_FIX, "スペースの使い方", "日本語の間の半角の空白は削除してください")
    ]
    assert findings[0].fix == "削除"