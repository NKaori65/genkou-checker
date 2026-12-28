from genkou_checker.finding import Finding, SEVERITY_FIX

RULE_NAME = "同じ語の連続"
MAX_TOKENS = 3
SKIPPED_POS = {"助詞", "補助記号", "空白", "記号"}


def check_repeated(tokens):
    findings = []
    i = 0
    while i < len(tokens):
        size = _repeat_size(tokens, i)
        if size == 0:
            i += 1
            continue
        findings.append(_finding(tokens, i, size))
        i += size * 2
    return findings


def _repeat_size(tokens, i):
    for size in range(1, MAX_TOKENS + 1):
        first = tokens[i:i + size]
        second = tokens[i + size:i + size * 2]
        if len(second) < size:
            return 0
        if _is_repeat(first, second):
            return size
    return 0


def _is_repeat(first, second):
    if first[0].pos[0] in SKIPPED_POS:
        return False
    if [t.surface for t in first] != [t.surface for t in second]:
        return False
    if first[-1].end != second[0].start:
        return False
    word = "".join(t.surface for t in first)
    return len(word) >= 2 and _is_kanji(word[0]) and "々" not in word


def _is_kanji(ch):
    return "\u4e00" <= ch <= "\u9fff"


def _finding(tokens, i, size):
    word = "".join(t.surface for t in tokens[i:i + size])
    message = f"『{word}』が続けて2回出ています。"
    start = tokens[i].start
    end = tokens[i + size * 2 - 1].end
    return Finding(start, end, SEVERITY_FIX, RULE_NAME, message, word)