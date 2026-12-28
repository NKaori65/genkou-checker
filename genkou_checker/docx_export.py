from docx import Document
from docx.enum.text import WD_COLOR_INDEX

from genkou_checker.annotate import mark_run, runs_between, split_runs
from genkou_checker.finding import SEVERITY_CONFIRM, SEVERITY_FIX
from genkou_checker.grouping import group_findings
from genkou_checker.reader import paragraph_text
from genkou_checker.segments import split_line
from genkou_checker.settings import DEFAULT_AUTHOR

MIXED_NOTE = "以下の該当箇所には、コメントを入れずにマーカーだけをつけています。"
MARKER_COLORS = {
    SEVERITY_FIX: WD_COLOR_INDEX.PINK,
    SEVERITY_CONFIRM: WD_COLOR_INDEX.TURQUOISE,
}


def export_docx(text, findings, path, author=DEFAULT_AUTHOR, source=None):
    if source is None:
        document = Document()
        for line in text.split("\n"):
            document.add_paragraph(line)
    else:
        document = Document(source)
    first_runs, last_runs = _mark_findings(document, findings)
    noted, skipped = _split_mixed(findings)
    commented = {i for i in first_runs if id(findings[i]) not in skipped}
    for ids in _group_by_range(findings, commented):
        document.add_comment(
            runs=[first_runs[ids[0]], last_runs[ids[0]]],
            text=_merged_text([findings[i] for i in ids], noted),
            author=author,
            initials=author[:2],
        )
    document.save(path)


def _mark_findings(document, findings):
    first_runs = {}
    last_runs = {}
    offset = 0
    for paragraph in document.paragraphs:
        line = paragraph_text(paragraph)
        position = 0
        for segment in split_line(line, offset, findings):
            end = position + len(segment.text)
            if segment.finding_ids:
                split_runs(paragraph, [position, end])
                for run in runs_between(paragraph, position, end):
                    mark_run(run, MARKER_COLORS[segment.severity])
                    for i in segment.finding_ids:
                        first_runs.setdefault(i, run)
                        last_runs[i] = run
            position = end
        offset += len(line) + 1
    return first_runs, last_runs


def _split_mixed(findings):
    noted = set()
    skipped = set()
    for group in group_findings(findings):
        if len(group) > 1:
            noted.add(id(group[0]))
            skipped.update(id(finding) for finding in group[1:])
    return noted, skipped


def _group_by_range(findings, commented):
    groups = {}
    for i, finding in enumerate(findings):
        if i in commented:
            groups.setdefault((finding.start, finding.end), []).append(i)
    return groups.values()


def _merged_text(findings, noted):
    ordered = sorted(findings, key=lambda f: f.severity != SEVERITY_FIX)
    return "\n".join(_comment_text(f, id(f) in noted) for f in ordered)


def _comment_text(finding, noted):
    text = f"【{finding.severity}】{finding.rule}：{finding.message}"
    if noted:
        return f"{text}\n{MIXED_NOTE}"
    if finding.fix:
        text += f"\n→{finding.fix}"
    return text