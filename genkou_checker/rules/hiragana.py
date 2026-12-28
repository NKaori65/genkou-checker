from genkou_checker.matching import find_words
from genkou_checker.rules.mixed import mixed_findings

RULE_NAME = "ひらく漢字"


def check_hiragana(text, words, tokens=None):
    findings = []
    for entry in words:
        word = entry["word"]
        hiragana = entry["hiragana"]
        exceptions = tuple(entry.get("except_next", []))
        closed = [
            match.span()
            for match in find_words(text, word, tokens)
            if not text.startswith(exceptions, match.end())
        ]
        opened = sorted(
            match.span()
            for form in hiragana.split("／")
            for match in find_words(text, form, tokens)
        )
        if closed and opened:
            found = {word: closed, hiragana: opened}
            findings.extend(mixed_findings(found, RULE_NAME))
    return sorted(findings, key=lambda f: f.start)