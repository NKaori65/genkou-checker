import pytest

from genkou_checker.wordlists import (
    WordListError,
    load_hiragana_words,
    load_juugen_words,
    load_variant_groups,
)


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_variant_groups_are_loaded(tmp_path):
    path = write(tmp_path, "v.json", '{"groups": [["ください", "下さい"]]}')
    assert load_variant_groups(path) == [["ください", "下さい"]]


def test_missing_variant_file_names_the_file(tmp_path):
    with pytest.raises(WordListError) as error:
        load_variant_groups(tmp_path / "v.json")
    assert "v.json" in str(error.value)


def test_broken_json_names_the_file(tmp_path):
    path = write(tmp_path, "v.json", '{"groups": [')
    with pytest.raises(WordListError) as error:
        load_variant_groups(path)
    assert "v.json" in str(error.value)


def test_variant_file_without_groups_is_an_error(tmp_path):
    path = write(tmp_path, "v.json", "{}")
    with pytest.raises(WordListError):
        load_variant_groups(path)


def test_variant_group_with_one_word_is_an_error(tmp_path):
    path = write(tmp_path, "v.json", '{"groups": [["ください"]]}')
    with pytest.raises(WordListError):
        load_variant_groups(path)


def test_hiragana_words_are_loaded(tmp_path):
    text = '{"words": [{"word": "何", "hiragana": "なに", "except_next": ["度"]}]}'
    path = write(tmp_path, "h.json", text)
    assert load_hiragana_words(path) == [
        {"word": "何", "hiragana": "なに", "except_next": ["度"]}
    ]


def test_hiragana_word_without_exceptions_is_loaded(tmp_path):
    text = '{"words": [{"word": "出来る", "hiragana": "できる"}]}'
    path = write(tmp_path, "h.json", text)
    assert load_hiragana_words(path) == [{"word": "出来る", "hiragana": "できる"}]


def test_hiragana_entry_without_word_is_an_error(tmp_path):
    path = write(tmp_path, "h.json", '{"words": [{"hiragana": "できる"}]}')
    with pytest.raises(WordListError) as error:
        load_hiragana_words(path)
    assert "h.json" in str(error.value)


def test_hiragana_exceptions_must_be_a_list(tmp_path):
    text = '{"words": [{"word": "何", "hiragana": "なに", "except_next": "度"}]}'
    path = write(tmp_path, "h.json", text)
    with pytest.raises(WordListError):
        load_hiragana_words(path)


def test_missing_hiragana_file_names_the_file(tmp_path):
    with pytest.raises(WordListError) as error:
        load_hiragana_words(tmp_path / "h.json")
    assert "h.json" in str(error.value)


def test_juugen_words_are_loaded(tmp_path):
    text = '{"words": [{"word": "まず最初", "fix": "最初"}]}'
    path = write(tmp_path, "j.json", text)
    assert load_juugen_words(path) == [{"word": "まず最初", "fix": "最初"}]


def test_juugen_entry_without_fix_is_an_error(tmp_path):
    path = write(tmp_path, "j.json", '{"words": [{"word": "まず最初"}]}')
    with pytest.raises(WordListError) as error:
        load_juugen_words(path)
    assert "j.json" in str(error.value)


def test_missing_juugen_file_names_the_file(tmp_path):
    with pytest.raises(WordListError) as error:
        load_juugen_words(tmp_path / "j.json")
    assert "j.json" in str(error.value)