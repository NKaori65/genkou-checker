import re


def find_words(text, word, tokens=None):
    matches = list(re.finditer(re.escape(word), text))
    if tokens is None or not matches:
        return matches
    starts = {t.start for t in tokens}
    ends = {t.end for t in tokens}
    return [m for m in matches if m.start() in starts and m.end() in ends]