from genkou_checker.morph import tokenize


def test_tokens_have_surface_and_positions():
    tokens = tokenize("ください。")
    assert [(t.surface, t.start, t.end) for t in tokens] == [
        ("ください", 0, 4),
        ("。", 4, 5),
    ]


def test_variants_have_the_same_normalized_form():
    a = tokenize("ください")[0]
    b = tokenize("下さい")[0]
    assert a.normalized == b.normalized == "下さる"
    assert a.reading == b.reading


def test_positions_continue_across_lines():
    tokens = tokenize("ください\nください")
    assert [t.start for t in tokens] == [0, 5]


def test_particle_has_a_two_level_part_of_speech():
    tokens = tokenize("全てを見た")
    particle = [t for t in tokens if t.surface == "を"][0]
    assert particle.pos == ("助詞", "格助詞")


def test_empty_text_has_no_tokens():
    assert tokenize("") == []