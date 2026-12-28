from genkou_checker.settings import (
    DARK,
    LIGHT,
    load_disabled_rules,
    load_ignored_words,
    load_mode,
    other_mode,
    save_disabled_rules,
    save_ignored_words,
    save_mode,
)


def test_default_is_dark_when_there_is_no_file(tmp_path):
    assert load_mode(tmp_path / "settings.json") == DARK


def test_saved_mode_is_loaded(tmp_path):
    path = tmp_path / "settings.json"
    save_mode(LIGHT, path)
    assert load_mode(path) == LIGHT


def test_broken_file_falls_back_to_dark(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{", encoding="utf-8")
    assert load_mode(path) == DARK


def test_unknown_mode_falls_back_to_dark(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"mode": "green"}', encoding="utf-8")
    assert load_mode(path) == DARK


def test_failure_to_save_is_ignored(tmp_path):
    save_mode(LIGHT, tmp_path)
    assert load_mode(tmp_path) == DARK


def test_other_mode_switches_both_ways():
    assert other_mode(DARK) == LIGHT
    assert other_mode(LIGHT) == DARK


def test_ignored_words_are_empty_at_first(tmp_path):
    assert load_ignored_words(tmp_path / "settings.json") == []


def test_ignored_words_are_saved_without_blanks_and_repeats(tmp_path):
    path = tmp_path / "settings.json"
    save_ignored_words([" 何某 ", "", "何某", "一二三"], path)
    assert load_ignored_words(path) == ["何某", "一二三"]


def test_broken_ignored_words_are_skipped(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"ignored_words": 1}', encoding="utf-8")
    assert load_ignored_words(path) == []


def test_saved_disabled_rules_are_loaded(tmp_path):
    path = tmp_path / "settings.json"
    save_disabled_rules(["表記ゆれ"], path)
    assert load_disabled_rules(path) == ["表記ゆれ"]


def test_saving_options_keeps_the_mode(tmp_path):
    path = tmp_path / "settings.json"
    save_mode(LIGHT, path)
    save_ignored_words(["何某"], path)
    assert load_mode(path) == LIGHT
