"""Report invisible characters and replace unusual spaces in text files."""

import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

ALLOWED_CONTROL_CHARACTERS = frozenset({"\t", "\n", "\r"})
INVISIBLE_CATEGORIES = frozenset({"Cc", "Cf", "Zl", "Zp"})
SPACE_CATEGORY = "Zs"
EMOJI_CATEGORY = "So"
ZERO_WIDTH_JOINER = "\u200d"
EMOJI_VARIATION_SELECTOR = "\ufe0f"
SKIN_TONE_MODIFIERS = range(0x1F3FB, 0x1F400)
BLACK_FLAG = "\U0001f3f4"
TAG_CHARACTERS = range(0xE0020, 0xE0080)


@dataclass(frozen=True)
class InvisibleCharacter:
    """An invisible character found in a file.

    Attributes:
        line_number (int): The 1-based line number.
        column (int): The 1-based column, counted in characters.
        character (str): The invisible character.
    """

    line_number: int
    column: int
    character: str

    def describe(self) -> str:
        """Return the character's code point and Unicode name, such as `U+200B ZERO WIDTH SPACE`.

        Returns:
            str: The description of the character.
        """
        code_point = f"U+{ord(self.character):04X}"
        name = unicodedata.name(self.character, "")
        if len(name) == 0:
            return code_point

        return f"{code_point} {name}"


def is_emoji_modifier(character: str) -> bool:
    """Return whether a character modifies the emoji before it, such as a skin tone.

    Args:
        character (str): The character to check.

    Returns:
        bool: True if the character is a skin tone modifier or the emoji variation selector.
    """
    if character == EMOJI_VARIATION_SELECTOR:
        return True

    return ord(character) in SKIN_TONE_MODIFIERS


def is_emoji_joiner(line: str, index: int) -> bool:
    """Return whether the zero-width joiner at an index joins two emoji, such as in a family emoji.

    Args:
        line (str): The line containing the joiner.
        index (int): The index of the joiner in the line.

    Returns:
        bool: True if the joiner sits between two emoji.
    """
    next_index = index + 1
    if next_index >= len(line):
        return False
    if unicodedata.category(line[next_index]) != EMOJI_CATEGORY:
        return False

    # Skip modifiers so a joiner after a skin-toned emoji still finds the emoji itself
    previous_index = index - 1
    while previous_index >= 0:
        if not is_emoji_modifier(line[previous_index]):
            break
        previous_index -= 1

    if previous_index < 0:
        return False

    return unicodedata.category(line[previous_index]) == EMOJI_CATEGORY


def is_flag_tag(line: str, index: int) -> bool:
    """Return whether the tag character at an index belongs to a flag emoji, such as England's.

    Args:
        line (str): The line containing the tag character.
        index (int): The index of the tag character in the line.

    Returns:
        bool: True if the tag characters before it start right after the black flag emoji.
    """
    start_index = index
    while start_index > 0:
        if ord(line[start_index - 1]) not in TAG_CHARACTERS:
            break
        start_index -= 1

    if start_index == 0:
        return False

    return line[start_index - 1] == BLACK_FLAG


def is_invisible(line: str, index: int) -> bool:
    """Return whether the character at an index is an invisible character that should be reported.

    Tabs, line feeds, and carriage returns are allowed, as are the joiners and tags inside emoji.

    Args:
        line (str): The line containing the character.
        index (int): The index of the character in the line.

    Returns:
        bool: True if the character is invisible and not allowed.
    """
    character = line[index]
    if character in ALLOWED_CONTROL_CHARACTERS:
        return False
    if unicodedata.category(character) not in INVISIBLE_CATEGORIES:
        return False
    if character == ZERO_WIDTH_JOINER:
        return not is_emoji_joiner(line, index)
    if ord(character) in TAG_CHARACTERS:
        return not is_flag_tag(line, index)

    return True


def find_invisible_characters(text: str) -> list[InvisibleCharacter]:
    """Find the invisible characters in a text.

    Args:
        text (str): The text to search.

    Returns:
        list[InvisibleCharacter]: The invisible characters, in the order they appear.
    """
    invisible_characters: list[InvisibleCharacter] = []
    lines = text.split("\n")
    for line_index, line in enumerate(lines):
        for index, character in enumerate(line):
            if not is_invisible(line, index):
                continue
            invisible_character = InvisibleCharacter(line_index + 1, index + 1, character)
            invisible_characters.append(invisible_character)

    return invisible_characters


def is_unusual_space(character: str) -> bool:
    """Return whether a character is a space other than the ASCII space, such as a no-break space.

    Args:
        character (str): The character to check.

    Returns:
        bool: True if the character is a Unicode space separator other than the ASCII space.
    """
    if character == " ":
        return False

    return unicodedata.category(character) == SPACE_CATEGORY


def replace_unusual_spaces(text: str) -> str:
    """Replace every space character other than the ASCII space with an ASCII space.

    Args:
        text (str): The text to fix.

    Returns:
        str: The text with unusual spaces replaced.
    """
    characters: list[str] = []
    for character in text:
        if is_unusual_space(character):
            characters.append(" ")
            continue
        characters.append(character)

    return "".join(characters)


def check_file(path: Path) -> bool:
    """Replace unusual spaces in a file and report its invisible characters.

    Files that are not valid UTF-8 are skipped.

    Args:
        path (Path): The file to check.

    Returns:
        bool: True if the file was changed or has invisible characters.
    """
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return False

    has_problems = False
    fixed_text = replace_unusual_spaces(text)
    if fixed_text != text:
        path.write_bytes(fixed_text.encode("utf-8"))
        print(f"{path}: replaced unusual spaces with ASCII spaces")
        has_problems = True

    invisible_characters = find_invisible_characters(fixed_text)
    for invisible_character in invisible_characters:
        location = f"{path}:{invisible_character.line_number}:{invisible_character.column}"
        print(f"{location}: invisible character {invisible_character.describe()}")
        has_problems = True

    return has_problems


def main() -> int:
    has_problems = False
    for argument in sys.argv[1:]:
        file_has_problems = check_file(Path(argument))
        if file_has_problems:
            has_problems = True

    if has_problems:
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())


__all__ = [
    "InvisibleCharacter",
    "find_invisible_characters",
    "replace_unusual_spaces",
    "check_file",
]
