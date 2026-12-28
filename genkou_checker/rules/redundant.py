from genkou_checker.finding import SEVERITY_FIX, Finding

RULE_NAME = "二重表現"


def check_redundant(text, words):
    findings = []
    for entry in words:
        word = entry["word"]
        start = text.find(word)
        while start != -1:
            end = start + len(word)
            findings.append(
                Finding(
                    start,
                    end,
                    SEVERITY_FIX,
                    RULE_NAME,
                    f"「{word}」は二重表現です",
                    entry["fix"],
                )
            )
            start = text.find(word, end)
    return findings