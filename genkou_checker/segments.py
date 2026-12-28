from dataclasses import dataclass

from genkou_checker.finding import SEVERITY_CONFIRM, SEVERITY_FIX


@dataclass(frozen=True)
class Segment:
    text: str
    severity: str | None
    finding_ids: tuple


def split_line(line, line_start, findings):
    if not line:
        return []
    ranges = _local_ranges(line, line_start, findings)
    points = {0, len(line)}
    for _, start, end in ranges:
        points.update((start, end))
    points = sorted(points)
    segments = []
    for a, b in zip(points, points[1:]):
        ids = tuple(i for i, start, end in ranges if start <= a and b <= end)
        segments.append(Segment(line[a:b], _top_severity(ids, findings), ids))
    return segments


def _local_ranges(line, line_start, findings):
    ranges = []
    for i, f in enumerate(findings):
        start = max(f.start - line_start, 0)
        end = min(f.end - line_start, len(line))
        if start < end:
            ranges.append((i, start, end))
    return ranges


def _top_severity(ids, findings):
    severities = {findings[i].severity for i in ids}
    if SEVERITY_FIX in severities:
        return SEVERITY_FIX
    if SEVERITY_CONFIRM in severities:
        return SEVERITY_CONFIRM
    return None