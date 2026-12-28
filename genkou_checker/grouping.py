from genkou_checker.rules import hiragana, variants

MIXED_RULES = {variants.RULE_NAME, hiragana.RULE_NAME}


def group_findings(findings):
    groups = []
    mixed = {}
    for finding in findings:
        if finding.rule not in MIXED_RULES:
            groups.append([finding])
            continue
        key = (finding.rule, finding.message)
        if key not in mixed:
            mixed[key] = []
            groups.append(mixed[key])
        mixed[key].append(finding)
    return groups