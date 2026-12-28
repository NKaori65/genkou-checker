from genkou_checker.counting import count_chars, count_lines


def test_count_chars_ignores_spaces_and_newlines():
    assert count_chars("あ い\nう　え") == 4


def test_count_chars_ignores_tabs():
    assert count_chars("あ\tい") == 2


def test_count_chars_empty():
    assert count_chars("") == 0


def test_count_lines_two_lines():
    assert count_lines("あ い\nう　え") == 2


def test_count_lines_ignores_blank_lines():
    assert count_lines("あ\n\nい") == 2


def test_count_lines_ignores_whitespace_only_lines():
    assert count_lines("あ\n　\nい") == 2


def test_count_lines_empty():
    assert count_lines("") == 0