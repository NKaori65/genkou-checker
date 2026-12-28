from genkou_checker.finding import Finding, SEVERITY_CONFIRM, SEVERITY_FIX
from genkou_checker.segments import Segment, split_line


def finding(start, end, severity):
    return Finding(start, end, severity, "ルール", "メッセージ")


def test_line_without_findings_is_one_segment():
    assert split_line("あいう", 0, []) == [Segment("あいう", None, ())]


def test_finding_in_the_middle_splits_the_line():
    findings = [finding(1, 2, SEVERITY_FIX)]
    assert split_line("あいう", 0, findings) == [
        Segment("あ", None, ()),
        Segment("い", SEVERITY_FIX, (0,)),
        Segment("う", None, ()),
    ]


def test_line_start_is_subtracted_from_positions():
    findings = [finding(5, 6, SEVERITY_FIX)]
    assert split_line("いう", 4, findings) == [
        Segment("い", None, ()),
        Segment("う", SEVERITY_FIX, (0,)),
    ]


def test_partially_overlapping_findings_are_split():
    findings = [finding(0, 2, SEVERITY_FIX), finding(1, 3, SEVERITY_CONFIRM)]
    assert split_line("あいう", 0, findings) == [
        Segment("あ", SEVERITY_FIX, (0,)),
        Segment("い", SEVERITY_FIX, (0, 1)),
        Segment("う", SEVERITY_CONFIRM, (1,)),
    ]


def test_fix_wins_over_confirm_on_the_same_range():
    findings = [finding(0, 1, SEVERITY_CONFIRM), finding(0, 1, SEVERITY_FIX)]
    assert split_line("あ", 0, findings) == [Segment("あ", SEVERITY_FIX, (0, 1))]


def test_confirm_only_segment_is_confirm():
    findings = [finding(0, 1, SEVERITY_CONFIRM)]
    assert split_line("あ", 0, findings) == [Segment("あ", SEVERITY_CONFIRM, (0,))]


def test_empty_line_has_no_segments():
    assert split_line("", 0, []) == []


def test_finding_on_another_line_is_ignored():
    findings = [finding(0, 1, SEVERITY_FIX)]
    assert split_line("い", 2, findings) == [Segment("い", None, ())]


def test_finding_ids_are_positions_in_the_whole_list():
    findings = [finding(5, 6, SEVERITY_FIX), finding(0, 1, SEVERITY_CONFIRM)]
    assert split_line("あ", 0, findings) == [Segment("あ", SEVERITY_CONFIRM, (1,))]