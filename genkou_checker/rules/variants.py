from genkou_checker.matching import find_words
from genkou_checker.rules.mixed import mixed_findings

RULE_NAME = "表記ゆれ"


def check_variants(text, groups, tokens=None):
    findings = []
    for group in groups:
        found = {}
        for word in group:
            spans = [match.span() for match in find_words(text, word, tokens)]
            if spans:
                found[word] = spans
        if len(found) >= 2:
            findings.extend(mixed_findings(found, RULE_NAME))
    return sorted(findings, key=lambda f: f.start)