from genkou_checker.finding import Finding, SEVERITY_CONFIRM

RULE_NAME = "括弧の対応"
PAIRS = {"「": "」", "『": "』", "（": "）"}
CLOSERS = set(PAIRS.values())
HALF_WIDTH = "()"


def check_brackets(text):
    findings = _check_half_width(text)
    offset = 0
    for line in text.split("\n"):
        findings.extend(_check_line(line, offset))
        offset += len(line) + 1
    return sorted(findings, key=lambda f: f.start)


def _check_line(line, offset):
    findings = []
    stack = []
    for i, ch in enumerate(line):
        pos = offset + i
        if ch in PAIRS:
            if any(opener == ch for opener, _ in stack):
                message = (
                    f"{ch} が同じ種類の括弧の中にあります。"
                    "直す場合は、内側を別の括弧にする形が候補です。"
                )
                findings.append(_finding(pos, message))
            stack.append((ch, pos))
        elif ch in CLOSERS:
            if not stack:
                message = (
                    f"{ch} に対応する開き括弧がありません。"
                    "直す場合は、開き括弧を足すか、この括弧を取る形が候補です。"
                )
                findings.append(_finding(pos, message))
                continue
            opener, _ = stack.pop()
            if PAIRS[opener] != ch:
                message = (
                    "括弧の種類が対応していません。"
                    "直す場合は、開き括弧と同じ種類にする形が候補です。"
                )
                findings.append(_finding(pos, message))
    for opener, pos in stack:
        message = (
            f"{opener} が閉じられていません。"
            "直す場合は、閉じ括弧を足す形が候補です。"
        )
        findings.append(_finding(pos, message))
    return findings


def _finding(pos, message):
    return Finding(pos, pos + 1, SEVERITY_CONFIRM, RULE_NAME, message)


def _check_half_width(text):
    findings = []
    for i, ch in enumerate(text):
        if ch in HALF_WIDTH:
            message = f"半角の {ch} があります。直す場合は、全角の括弧が候補です。"
            findings.append(Finding(i, i + 1, SEVERITY_CONFIRM, RULE_NAME, message))
    return findings