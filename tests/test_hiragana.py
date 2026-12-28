from genkou_checker.finding import Finding, SEVERITY_CONFIRM
from genkou_checker.morph import Token
from genkou_checker.rules.hiragana import check_hiragana

WORDS = [
    {"word": "出来る", "hiragana": "できる"},
    {
        "word": "何",
        "hiragana": "なに／なん",
        "except_next": ["度", "人", "時間", "日", "年"],
    },
]


def make_tokens(*surfaces):
    tokens = []
    start = 0
    for surface in surfaces:
        end = start + len(surface)
        tokens.append(Token(surface, start, end, (), surface, ""))
        start = end
    return tokens


def positions(text, words=WORDS, tokens=None):
    return [(f.start, f.end) for f in check_hiragana(text, words, tokens)]


def test_mixed_forms_are_reported_at_both():
    assert positions("出来るとできる") == [(0, 3), (4, 7)]


def test_kanji_form_alone_is_not_reported():
    assert positions("出来る") == []


def test_hiragana_form_is_not_reported():
    assert positions("できる") == []


def test_word_before_an_exception_is_not_reported():
    assert positions("何度となに") == []
    assert positions("何人となに") == []
    assert positions("何時間となに") == []


def test_word_without_exception_is_reported():
    assert positions("何となに") == [(0, 1), (2, 4)]


def test_exception_is_judged_per_occurrence():
    assert positions("何度も何となに") == [(3, 4), (5, 7)]


def test_several_readings_are_counted_together():
    findings = check_hiragana("何となにとなん", WORDS)
    assert [f.fix for f in findings] == ["なに／なん", "", ""]


def test_finding_fields():
    findings = check_hiragana("出来るとできる", WORDS)
    assert findings[0] == Finding(
        0,
        3,
        SEVERITY_CONFIRM,
        "ひらく漢字",
        "「出来る」と「できる」が混在しています。統一する場合は、いずれかにそろえる形が候補です。",
    )


def test_minority_gets_the_majority_as_the_fix():
    findings = check_hiragana("出来るとできるとできる", WORDS)
    assert [f.fix for f in findings] == ["できる", "", ""]
    assert findings[0].message == (
        "「出来る」1件、「できる」2件です。統一する場合は、多い方の「できる」が候補です。"
    )


def test_findings_are_sorted_by_position():
    assert positions("なにが出来るとできると何") == [(0, 2), (3, 6), (7, 10), (11, 12)]


def test_empty_list_has_no_findings():
    assert positions("出来るとできる", []) == []


def test_empty_text_has_no_findings():
    assert positions("") == []


def test_単語の一部には反応しない():
    tokens = make_tokens("幾何学", "と", "なに")
    assert positions("幾何学となに", tokens=tokens) == []


def test_単語として出た箇所だけ指摘する():
    words = [{"word": "事", "hiragana": "こと"}]
    tokens = make_tokens("仕事", "の", "事", "と", "こと")
    assert positions("仕事の事とこと", words, tokens) == [(3, 4), (5, 7)]


def test_複数の単語にまたがる語も指摘する():
    words = [{"word": "という事", "hiragana": "ということ"}]
    tokens = make_tokens("と", "いう", "事", "と", "いう", "こと")
    assert positions("という事ということ", words, tokens) == [(0, 4), (4, 9)]


def test_単語の途中で終わる一致は指摘しない():
    words = [{"word": "出来", "hiragana": "でき"}]
    tokens = make_tokens("出来事", "と", "でき")
    assert positions("出来事とでき", words, tokens) == []