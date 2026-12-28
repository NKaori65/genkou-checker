from dataclasses import dataclass

from genkou_checker.checker import run_check
from genkou_checker.docx_export import export_docx
from genkou_checker.finding import SEVERITY_CONFIRM, SEVERITY_FIX
from genkou_checker.grouping import group_findings
from genkou_checker.reader import FileReadError, load_text
from genkou_checker.rules import (
    brackets,
    hiragana,
    particles,
    redundant,
    repeated,
    spaces,
    symbols,
    variants,
)
from genkou_checker.settings import DEFAULT_AUTHOR
from genkou_checker.wordlists import WordListError

SPACE_NAMES = {" ": "[半角空白]", "　": "[全角空白]", "\t": "[タブ]"}

RULE_ORDER = [
    brackets.RULE_NAME,
    symbols.RULE_NAME,
    spaces.RULE_NAME,
    variants.RULE_NAME,
    particles.RULE_NAME,
    repeated.RULE_NAME,
    redundant.RULE_NAME,
    hiragana.RULE_NAME,
]


@dataclass(frozen=True)
class Card:
    severity: str
    rule: str
    surface: str
    fix: str
    message: str


class CheckerSession:
    def __init__(self, load_wordlists, load_options=lambda: ((), ())):
        self._load_wordlists = load_wordlists
        self._load_options = load_options
        self._checked_text = None
        self.result = None

    @property
    def can_export(self):
        return self.result is not None

    def check(self, text):
        if not text.strip():
            self._reset()
            return "原稿を貼り付けてください。"
        try:
            variant_groups, hiragana_words, juugen_words = self._load_wordlists()
        except WordListError as error:
            self._reset()
            return str(error)
        self._checked_text = text
        ignored_words, disabled_rules = self._load_options()
        self.result = run_check(
            text,
            variant_groups,
            hiragana_words,
            juugen_words,
            ignored_words,
            disabled_rules,
        )
        self._groups = group_findings(self.result.findings)
        self._clicks = {}
        return ""

    def text_changed(self, text):
        if self.result is not None and text != self._checked_text:
            self._reset()
            return "もう一度点検してください。"
        return ""

    def options_changed(self):
        if self.result is None:
            return ""
        self._reset()
        return "もう一度点検してください。"

    def export(self, path, author=DEFAULT_AUTHOR, source=None):
        if not self.can_export:
            raise ValueError("点検してから書き出してください。")
        export_docx(
            self._checked_text, self.result.findings, path, author, source
        )

    def matches(self, source):
        try:
            return load_text(source) == self._checked_text
        except FileReadError:
            return False

    def summary(self):
        if self.result is None:
            return ""
        result = self.result
        by_rule = result.count_by_rule()
        fix = result.count_by_severity(SEVERITY_FIX)
        confirm = result.count_by_severity(SEVERITY_CONFIRM)
        lines = [
            f"文字数：{result.char_count}　行数：{result.line_count}",
            f"【{SEVERITY_FIX}】{fix}件　【{SEVERITY_CONFIRM}】{confirm}件",
        ]
        for rule in RULE_ORDER:
            lines.append(f"　{rule}：{by_rule.get(rule, 0)}件")
        return "\n".join(lines)

    def rows(self):
        if self.result is None:
            return []
        return [
            (f.severity, self._visible(f.start, f.end), f.fix)
            for f in self.result.findings
        ]

    def cards(self):
        if self.result is None:
            return []
        return [self._card(group) for group in self._groups]

    def marks(self):
        if self.result is None:
            return []
        return [(f.start, f.end, f.severity) for f in self.result.findings]

    def counts(self):
        if self.result is None:
            return 0, 0, 0
        severities = [group[0].severity for group in self._groups]
        fix = severities.count(SEVERITY_FIX)
        confirm = severities.count(SEVERITY_CONFIRM)
        return len(self._groups), fix, confirm

    def footer(self):
        if self.result is None:
            return ""
        rules = [group[0].rule for group in self._groups]
        parts = [
            f"文字数：{self.result.char_count}",
            f"行数：{self.result.line_count}",
        ]
        parts += [f"{rule}{rules.count(rule)}" for rule in RULE_ORDER if rule in rules]
        return "　".join(parts)

    def span(self, index):
        group = self._groups[index]
        click = self._clicks.get(index, 0)
        self._clicks[index] = click + 1
        finding = group[click % len(group)]
        return finding.start, finding.end

    def _card(self, group):
        first = group[0]
        surface, fix = "", ""
        if len(group) == 1:
            surface = self._visible(first.start, first.end)
            fix = first.fix
        return Card(first.severity, first.rule, surface, fix, first.message)

    def _visible(self, start, end):
        return "".join(SPACE_NAMES.get(c, c) for c in self._checked_text[start:end])

    def _reset(self):
        self._checked_text = None
        self.result = None
