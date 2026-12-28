from genkou_checker.finding import Finding, SEVERITY_CONFIRM


def mixed_findings(found, rule):
    counts = {surface: len(spans) for surface, spans in found.items()}
    majority = _majority(counts)
    message = _message(counts, majority)
    findings = []
    for surface, spans in found.items():
        fix = majority if surface != majority else ""
        for start, end in spans:
            findings.append(Finding(start, end, SEVERITY_CONFIRM, rule, message, fix))
    return sorted(findings, key=lambda f: f.start)


def _majority(counts):
    top = max(counts.values())
    leaders = [surface for surface, count in counts.items() if count == top]
    return leaders[0] if len(leaders) == 1 else ""


def _message(counts, majority):
    if len(set(counts.values())) == 1:
        names = "と".join(f"「{surface}」" for surface in counts)
        return f"{names}が混在しています。統一する場合は、いずれかにそろえる形が候補です。"
    listing = "、".join(f"「{surface}」{count}件" for surface, count in counts.items())
    if not majority:
        return f"{listing}です。統一する場合は、いずれかにそろえる形が候補です。"
    return f"{listing}です。統一する場合は、多い方の「{majority}」が候補です。"