from genkou_checker.settings import (
    LIGHT,
    author_or_default,
    load_author,
    load_mode,
    save_author,
    save_mode,
)


def test_author_is_empty_when_there_is_no_file(tmp_path):
    assert load_author(tmp_path / "settings.json") == ""


def test_saved_author_is_loaded(tmp_path):
    path = tmp_path / "settings.json"
    save_author(" 山田 ", path)
    assert load_author(path) == "山田"


def test_saving_author_keeps_the_mode(tmp_path):
    path = tmp_path / "settings.json"
    save_mode(LIGHT, path)
    save_author("山田", path)
    assert load_mode(path) == LIGHT


def test_saving_mode_keeps_the_author(tmp_path):
    path = tmp_path / "settings.json"
    save_author("山田", path)
    save_mode(LIGHT, path)
    assert load_author(path) == "山田"


def test_blank_author_becomes_the_default():
    assert author_or_default("　 ") == "校正"


def test_entered_author_is_used():
    assert author_or_default("山田") == "山田"