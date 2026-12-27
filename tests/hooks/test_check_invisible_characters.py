from pathlib import Path

import check_invisible_characters
import pytest


@pytest.mark.parametrize(
    ("text", "expected_code_points"),
    [
        ("zero\u200bwidth", [0x200B]),
        ("soft\u00adhyphen", [0x00AD]),
        ("right\u202eto left", [0x202E]),
        ("\ufeffbyte order mark", [0xFEFF]),
        ("bell\x07", [0x07]),
        ("line\u2028separator", [0x2028]),
        ("stray joiner\u200d", [0x200D]),
        ("lone tag \U000e0067", [0xE0067]),
        ("tab\tand crlf\r\n", []),
        ("family \U0001f468\u200d\U0001f469\u200d\U0001f467", []),
        ("skin tone \U0001f44d\U0001f3fd\u200d\U0001f525", []),
        ("england \U0001f3f4\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f", []),
        ("caf\u00e9 \u03b5 \u2192 \u2014 \u201cquoted\u201d \u65e5\u672c\u8a9e", []),
    ],
)
def test_find_invisible_characters(text: str, expected_code_points: list[int]) -> None:
    invisible_characters = check_invisible_characters.find_invisible_characters(text)
    code_points = [ord(invisible.character) for invisible in invisible_characters]
    assert code_points == expected_code_points


def test_find_invisible_characters_reports_line_and_column() -> None:
    invisible_characters = check_invisible_characters.find_invisible_characters("first\nab\u200bc")
    assert invisible_characters == [check_invisible_characters.InvisibleCharacter(2, 3, "\u200b")]


def test_replace_unusual_spaces_keeps_other_whitespace() -> None:
    text = "non\u00a0breaking, thin\u2009space, ideographic\u3000space, tab\t, zero\u200bwidth"
    fixed_text = check_invisible_characters.replace_unusual_spaces(text)
    assert fixed_text == "non breaking, thin space, ideographic space, tab\t, zero\u200bwidth"


def test_check_file_fixes_spaces_and_reports_invisible_characters(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "notes.md"
    path.write_bytes("non\u00a0breaking\nzero\u200bwidth\n".encode())

    has_problems = check_invisible_characters.check_file(path)

    assert has_problems
    assert path.read_bytes().decode("utf-8") == "non breaking\nzero\u200bwidth\n"
    output = capsys.readouterr().out
    assert "replaced unusual spaces" in output
    assert "notes.md:2:5: invisible character U+200B ZERO WIDTH SPACE" in output


def test_check_file_passes_clean_and_non_utf8_files(tmp_path: Path) -> None:
    clean_path = tmp_path / "clean.md"
    clean_path.write_bytes(b"plain text\r\n")
    binary_path = tmp_path / "latin1.txt"
    binary_path.write_bytes(b"caf\xe9")

    assert not check_invisible_characters.check_file(clean_path)
    assert not check_invisible_characters.check_file(binary_path)
    assert binary_path.read_bytes() == b"caf\xe9"
