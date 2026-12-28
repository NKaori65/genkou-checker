import re

from genkou_checker.finding import Finding, SEVERITY_FIX

RULE_NAME = "スペースの使い方"
HALF = " "
FULL = "　"
TAB = "\t"


def check_spaces(text):
    findings = []
    offset = 0
    for line in text.split("\n"):
        for match in re.finditer("[ 　\t]+", line):
            problem = _problem(line, match.start(), match.end())
            if problem:
                message, fix = problem
                start = offset + match.start()
                end = offset + match.end()
                findings.append(
                    Finding(start, end, SEVERITY_FIX, RULE_NAME, message, fix)
                )
        offset += len(line) + 1
    return findings


def _problem(line, start, end):
    spaces = line[start:end]
    if end == len(line):
        return "行末の空白は削除してください", "削除"
    if TAB in spaces:
        return "タブは使わないでください", "削除"
    if start == 0:
        if HALF in spaces:
            return "字下げは全角の空白にしてください", "全角の空白1個"
        return None
    before, after = line[start - 1], line[end]
    if FULL in spaces:
        if spaces == FULL and before in "！？":
            return None
        return "文の途中の全角の空白は削除してください", "削除"
    if before.isascii() and after.isascii():
        return None
    return "日本語の間の半角の空白は削除してください", "削除"