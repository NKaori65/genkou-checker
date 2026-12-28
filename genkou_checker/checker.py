import re
from dataclasses import dataclass

from genkou_checker.counting import count_chars, count_lines
from genkou_checker.morph import tokenize
from genkou_checker.rules.brackets import check_brackets
from genkou_checker.rules.hiragana import RULE_NAME as HIRAGANA_RULE, check_hiragana
from genkou_checker.rules.orthography import check_orthography
from genkou_checker.rules.particles import check_particles
from genkou_checker.rules.redundant import check_redundant
from genkou_checker.rules.repeated import check_repeated
from genkou_checker.rules.spaces import check_spaces
from genkou_checker.rules.symbols import check_symbols
from genkou_checker.rules.variants import RULE_NAME as VARIANT_RULE, check_variants


@dataclass(frozen=True)
class CheckResult:
    findings: list
    char_count: int
    line_count: int

    def count_by_severity(self, severity):
        return sum(1 for f in self.findings if f.severity == severity)

    def count_by_rule(self):
        counts = {}
        for f in self.findings:
            counts[f.rule] = counts.get(f.rule, 0) + 1
        return counts


def run_check(
    text,
    variant_groups,
    hiragana_words,
    juugen_words=(),
    ignored_words=(),
    disabled_rules=(),
):
    spans = _ignored_spans(text, ignored_words)
    findings = []
    findings.extend(check_brackets(text))
    findings.extend(check_symbols(text))
    findings.extend(check_spaces(text))
    tokens = [t for t in tokenize(text) if not _is_inside(t, spans)]
    findings.extend(check_variants(text, variant_groups, tokens))
    findings.extend(check_orthography(tokens))
    findings.extend(check_particles(tokens))
    findings.extend(check_repeated(tokens))
    findings.extend(check_hiragana(text, hiragana_words, tokens))
    findings.extend(check_redundant(text, juugen_words))
    findings = [
        f
        for f in findings
        if f.rule not in disabled_rules and not _is_inside(f, spans)
    ]
    findings = _drop_duplicate_variants(findings)
    findings = _drop_variants_covered_by_hiragana(findings)
    findings.sort(key=lambda f: f.start)
    return CheckResult(findings, count_chars(text), count_lines(text))


def _ignored_spans(text, words):
    return [
        match.span()
        for word in words
        for match in re.finditer(re.escape(word), text)
    ]


def _is_inside(item, spans):
    return any(start <= item.start and item.end <= end for start, end in spans)


def _drop_duplicate_variants(findings):
    seen = set()
    result = []
    for f in findings:
        if f.rule == VARIANT_RULE:
            if (f.start, f.end) in seen:
                continue
            seen.add((f.start, f.end))
        result.append(f)
    return result


def _drop_variants_covered_by_hiragana(findings):
    covered = {(f.start, f.end) for f in findings if f.rule == HIRAGANA_RULE}
    return [
        f for f in findings if f.rule != VARIANT_RULE or (f.start, f.end) not in covered
    ]
