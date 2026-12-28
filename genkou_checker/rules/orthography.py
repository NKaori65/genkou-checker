from genkou_checker.rules.mixed import mixed_findings

RULE_NAME = "表記ゆれ"
SKIPPED_POS = {"補助記号", "空白", "記号"}


def check_orthography(tokens):
    groups = {}
    for token in tokens:
        if token.pos[0] in SKIPPED_POS:
            continue
        found = groups.setdefault((token.normalized, token.reading), {})
        found.setdefault(token.surface, []).append((token.start, token.end))
    findings = []
    for found in groups.values():
        if len(found) >= 2:
            findings.extend(mixed_findings(found, RULE_NAME))
    return sorted(findings, key=lambda f: f.start)