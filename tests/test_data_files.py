from pathlib import Path

from genkou_checker.wordlists import load_hiragana_words, load_juugen_words, load_variant_groups

DATA = Path(__file__).resolve().parents[1] / "data"


def test_bundled_variant_groups_are_valid():
    assert len(load_variant_groups(DATA / "variants.json")) >= 1


def test_bundled_hiragana_words_are_valid():
    assert len(load_hiragana_words(DATA / "hiragana.json")) >= 1


def test_bundled_juugen_words_are_valid():
    assert len(load_juugen_words(DATA / "juugen.json")) >= 1