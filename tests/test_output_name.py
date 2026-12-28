from datetime import datetime

from genkou_checker.output_name import default_name, is_source

NOW = datetime(2026, 12, 23, 13, 5)


def test_docx_keeps_the_original_name():
    assert default_name("C:/原稿/第1章.docx", NOW) == "kousei_第1章.docx"


def test_txt_uses_the_date_and_time():
    assert default_name("C:/原稿/第1章.txt", NOW) == "校正データ_20261223_1305.docx"


def test_pasted_text_uses_the_date_and_time():
    assert default_name(None, NOW) == "校正データ_20261223_1305.docx"


def test_the_opened_file_is_recognized(tmp_path):
    assert is_source(tmp_path / "a.docx", str(tmp_path / "a.docx")) is True


def test_another_file_is_not_the_source(tmp_path):
    assert is_source(tmp_path / "b.docx", tmp_path / "a.docx") is False


def test_nothing_is_the_source_for_pasted_text(tmp_path):
    assert is_source(tmp_path / "a.docx", None) is False