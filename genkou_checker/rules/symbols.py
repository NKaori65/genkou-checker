import re

from genkou_checker.finding import Finding, SEVERITY_CONFIRM, SEVERITY_FIX

RULE_NAME = "記号の使い方"
ELLIPSIS = "\u2026"
DASH = "\u2015"
DASH_LOOKALIKES = "\u2014\u2500\uff0d"
ALLOWED_AFTER_EXCLAMATION = "\u3000！？」』\uff09\n"
CLOSING_QUOTES = "」』"
ELLIPSIS_SUBSTITUTES = "・{2,}|\\.{3,}"


def check_symbols(text):
    findings = []
    findings.extend(_check_odd_runs(text, ELLIPSIS))
    findings.extend(_check_odd_runs(text, DASH))
    findings.extend(_check_dash_lookalikes(text))
    findings.extend(_check_exclamation_space(text))
    findings.extend(_check_half_width(text))
    findings.extend(_check_punctuation_before_quote(text))
    findings.extend(_check_ellipsis_substitutes(text))
    return sorted(findings, key=lambda f: f.start)


def _check_odd_runs(text, mark):
    findings = []
    for match in re.finditer(re.escape(mark) + "+", text):
        if len(match.group()) % 2 == 1:
            message = f"{mark} は2個単位にしてください。"
            fix = mark * (len(match.group()) + 1)
            findings.append(_finding(match.start(), match.end(), message, fix))
    return findings


def _check_dash_lookalikes(text):
    findings = []
    for i, ch in enumerate(text):
        if ch in DASH_LOOKALIKES:
            message = f"ダッシュは『{DASH}』を2個にしてください。"
            findings.append(_finding(i, i + 1, message, DASH))
    return findings


def _check_exclamation_space(text):
    findings = []
    for i, ch in enumerate(text):
        if ch not in "！？":
            continue
        if i + 1 < len(text) and text[i + 1] not in ALLOWED_AFTER_EXCLAMATION:
            message = "！？のあとに全角の空白を入れてください。"
            findings.append(_finding(i, i + 1, message, ch + "\u3000"))
    return findings


def _check_half_width(text):
    findings = []
    for i, ch in enumerate(text):
        if ch in "!?":
            message = "半角の !? は全角にしてください。"
            findings.append(_finding(i, i + 1, message, "！" if ch == "!" else "？"))
    return findings


def _check_punctuation_before_quote(text):
    findings = []
    for i, ch in enumerate(text[:-1]):
        if ch in "、。" and text[i + 1] in CLOSING_QUOTES:
            message = (
                "閉じ括弧の直前の句読点です。"
                "直す場合は、削除が候補です。"
            )
            findings.append(_finding(i, i + 1, message, f"{ch}を削除", SEVERITY_CONFIRM))
    return findings


def _check_ellipsis_substitutes(text):
    findings = []
    for match in re.finditer(ELLIPSIS_SUBSTITUTES, text):
        message = (
            "三点リーダーの代わりの表記があります。"
            f"直す場合は、『{ELLIPSIS}』2個が候補です。"
        )
        fix = ELLIPSIS * 2
        finding = _finding(
            match.start(), match.end(), message, fix, SEVERITY_CONFIRM
        )
        findings.append(finding)
    return findings


def _finding(start, end, message, fix="", severity=SEVERITY_FIX):
    return Finding(start, end, severity, RULE_NAME, message, fix)