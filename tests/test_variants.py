from genkou_checker.finding import Finding, SEVERITY_CONFIRM
from genkou_checker.morph import Token
from genkou_checker.rules.variants import check_variants

GROUPS = [["ください", "下さい"], ["わかる", "分かる", "判る"]]


def make_tokens(*surfaces):
    tokens = []
    start = 0
    for surface in surfaces:
        end = start + len(surface)
        tokens.append(Token(surface, start, end, (), surface, ""))
        start = end
    return tokens


def positions(text, groups=GROUPS, tokens=None):
    return [(f.start, f.end) for f in check_variants(text, groups, tokens)]


def test_single_variant_has_no_findings():
    assert positions("ください") == []


def test_mixed_variants_are_reported_at_every_occurrence():
    assert positions("ください、下さい") == [(0, 4), (5, 8)]


def test_same_variant_repeated_has_no_findings():
    assert positions("下さい、下さい") == []


def test_empty_groups_have_no_findings():
    assert positions("ください下さい", []) == []


def test_all_occurrences_of_each_variant_are_reported():
    assert positions("ください下さいください") == [(0, 4), (4, 7), (7, 11)]


def test_finding_fields():
    findings = check_variants("ください下さい", GROUPS)
    assert findings[0] == Finding(
        0,
        4,
        SEVERITY_CONFIRM,
        "表記ゆれ",
        "「ください」と「下さい」が混在しています。統一する場合は、いずれかにそろえる形が候補です。",
    )


def test_message_lists_only_the_variants_that_appear():
    findings = check_variants("わかる、分かる", GROUPS)
    assert findings[0].message == "「わかる」と「分かる」が混在しています。統一する場合は、いずれかにそろえる形が候補です。"


def test_groups_are_checked_independently():
    assert positions("ください、下さい、わかる") == [(0, 4), (5, 8)]


def test_empty_text_has_no_findings():
    assert positions("") == []


def test_単語の一部は混在に数えない():
    tokens = make_tokens("仕事", "の", "こと")
    assert positions("仕事のこと", [["事", "こと"]], tokens) == []


def test_単語として混在していれば指摘する():
    tokens = make_tokens("事", "と", "こと")
    assert positions("事とこと", [["事", "こと"]], tokens) == [(0, 1), (2, 4)]


def test_minority_gets_the_majority_as_the_fix():
    findings = check_variants("ください下さいください", GROUPS)
    assert [f.fix for f in findings] == ["", "ください", ""]
    assert findings[0].message == (
        "「ください」2件、「下さい」1件です。統一する場合は、多い方の「ください」が候補です。"
    )


def test_tied_leaders_have_no_fix():
    findings = check_variants("わかる分かる分かる判る判る", GROUPS)
    assert [f.fix for f in findings] == ["", "", "", "", ""]
    assert findings[0].message == (
        "「わかる」1件、「分かる」2件、「判る」2件です。統一する場合は、いずれかにそろえる形が候補です。"
    )