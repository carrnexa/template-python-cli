"""Manage the changelog fragments under changes/.

The `append` command records an entry for the current branch, and the `compile` command turns every
fragment into a new CHANGELOG.md release section.
"""

import argparse
import shutil
import subprocess
import sys
import tomllib
from datetime import date
from pathlib import Path
from typing import Any

# Fragment file stems mapped to their CHANGELOG.md headings, in the order they appear in a release
CATEGORY_HEADINGS: dict[str, str] = {
    "breaking": "Breaking Changes",
    "added": "Added",
    "changed": "Changed",
    "deprecated": "Deprecated",
    "removed": "Removed",
    "fixed": "Fixed",
    "security": "Security",
}

UNRELEASED_HEADING = "## [Unreleased]"
UNRELEASED_LINK_PREFIX = "[Unreleased]: "
ENTRY_PREFIX = "- "


class ChangelogError(Exception):
    """Raised when the fragments or CHANGELOG.md are not in the expected format."""


def resolve_category_prefix(prefix: str, categories: list[str]) -> str:
    """Resolve a category name or any unique prefix of one, such as "a" for "added".

    An exact, case-insensitive match always wins, so a category whose name is a prefix of another
    stays reachable. Otherwise the prefix must match exactly one category.

    Args:
        prefix (str): The category name or prefix to resolve.
        categories (list[str]): The category stems to resolve against.

    Returns:
        str: The matching category stem.

    Raises:
        ChangelogError: If the prefix matches no category or more than one.
    """
    normalized_prefix = prefix.strip().lower()
    expected_categories = ", ".join(categories)
    if len(normalized_prefix) == 0:
        raise ChangelogError(
            f"{prefix!r} does not match a category, expected one of {expected_categories}"
        )

    if normalized_prefix in categories:
        return normalized_prefix

    matching_categories: list[str] = []
    for category in categories:
        if category.startswith(normalized_prefix):
            matching_categories.append(category)

    if len(matching_categories) == 0:
        raise ChangelogError(
            f"{prefix!r} does not match a category, expected one of {expected_categories}"
        )

    if len(matching_categories) > 1:
        candidates = " or ".join(matching_categories)
        raise ChangelogError(f"{prefix!r} could mean {candidates}, so type more of the name")

    return matching_categories[0]


def fragment_dir_name(branch_name: str) -> str:
    """Return the fragment directory name for a branch.

    Args:
        branch_name (str): The name of the branch, such as "feature/34-auth".

    Returns:
        str: The branch name with "/" replaced by "-", such as "feature-34-auth".
    """
    return branch_name.replace("/", "-")


def format_entry(message: str) -> str:
    """Format a message as a single "- " bullet entry.

    Args:
        message (str): The entry text, with or without the leading "- ".

    Returns:
        str: The entry with exactly one leading "- ".

    Raises:
        ChangelogError: If the message is empty or spans more than one line.
    """
    stripped_message = message.strip()
    if len(stripped_message) == 0:
        raise ChangelogError("entries cannot be empty")

    if "\n" in stripped_message:
        raise ChangelogError("entries must be a single line")

    if stripped_message.startswith(ENTRY_PREFIX):
        return stripped_message

    return f"{ENTRY_PREFIX}{stripped_message}"


def append_entry(fragment_text: str, entry: str) -> str:
    """Append an entry to the text of a fragment file.

    Args:
        fragment_text (str): The current contents of the fragment file, which may be empty.
        entry (str): The formatted entry to append.

    Returns:
        str: The updated contents, ending with a newline.
    """
    if len(fragment_text) == 0:
        return f"{entry}\n"

    # A file without a trailing newline would otherwise merge its last entry with the new one
    if not fragment_text.endswith("\n"):
        fragment_text += "\n"

    return f"{fragment_text}{entry}\n"


def parse_fragment_entries(fragment_text: str, fragment_name: str) -> list[str]:
    """Parse the bullet entries from the text of a single fragment file.

    Args:
        fragment_text (str): The contents of the fragment file.
        fragment_name (str): The fragment's path, used in error messages.

    Returns:
        list[str]: The entries in file order, each starting with "- ".

    Raises:
        ChangelogError: If a non-blank line is not a "- " bullet.
    """
    entries: list[str] = []
    for line_number, line in enumerate(fragment_text.splitlines(), start=1):
        stripped_line = line.strip()
        if len(stripped_line) == 0:
            continue

        if not stripped_line.startswith(ENTRY_PREFIX):
            location = f"{fragment_name}:{line_number}"
            raise ChangelogError(f"{location}: entries must be single '- ' bullet lines")

        entries.append(stripped_line)

    return entries


def render_release_section(
    version: str, release_date: date, entries_by_category: dict[str, list[str]]
) -> list[str]:
    """Render the lines of a release section, skipping categories without entries.

    Args:
        version (str): The version being released.
        release_date (date): The date recorded for the release.
        entries_by_category (dict[str, list[str]]): Entries keyed by category stem.

    Returns:
        list[str]: The section lines, starting with the version heading and with no trailing blank.
    """
    section_lines = [f"## [{version}] - {release_date.isoformat()}"]
    for category, heading in CATEGORY_HEADINGS.items():
        category_entries = entries_by_category.get(category, [])
        if len(category_entries) == 0:
            continue

        section_lines.extend(["", f"### {heading}", ""])
        section_lines.extend(category_entries)

    return section_lines


def build_release_links(unreleased_url: str, version: str) -> tuple[str, str]:
    """Build the updated Unreleased link and the new version link.

    Args:
        unreleased_url (str): The current target of the Unreleased link.
        version (str): The version being released.

    Returns:
        tuple[str, str]: The new Unreleased link line and the new version link line.

    Raises:
        ChangelogError: If the Unreleased link is neither a compare link nor a commits link.
    """
    new_tag = f"v{version}"

    # An existing release compares against its previous tag
    if "/compare/" in unreleased_url:
        repository_url, comparison = unreleased_url.split("/compare/", 1)
        if not comparison.endswith("...HEAD"):
            raise ChangelogError(f"unrecognized Unreleased link: {unreleased_url}")

        previous_tag = comparison.removesuffix("...HEAD")
        unreleased_link = f"{UNRELEASED_LINK_PREFIX}{repository_url}/compare/{new_tag}...HEAD"
        version_link = f"[{version}]: {repository_url}/compare/{previous_tag}...{new_tag}"
        return unreleased_link, version_link

    # The first release has no previous tag, so the Unreleased link points at the branch history
    if "/commits/" in unreleased_url:
        repository_url = unreleased_url.split("/commits/", 1)[0]
        unreleased_link = f"{UNRELEASED_LINK_PREFIX}{repository_url}/compare/{new_tag}...HEAD"
        version_link = f"[{version}]: {repository_url}/releases/tag/{new_tag}"
        return unreleased_link, version_link

    raise ChangelogError(f"unrecognized Unreleased link: {unreleased_url}")


def insert_release(
    changelog_text: str, version: str, release_date: date, entries_by_category: dict[str, list[str]]
) -> str:
    """Insert a release section below the Unreleased heading and update the comparison links.

    Args:
        changelog_text (str): The current contents of CHANGELOG.md.
        version (str): The version being released.
        release_date (date): The date recorded for the release.
        entries_by_category (dict[str, list[str]]): Entries keyed by category stem.

    Returns:
        str: The updated contents of CHANGELOG.md.

    Raises:
        ChangelogError: If the version already has a section or CHANGELOG.md is missing the
            Unreleased heading or link.
    """
    changelog_lines = changelog_text.splitlines()

    version_heading_prefix = f"## [{version}]"
    for line in changelog_lines:
        if line.startswith(version_heading_prefix):
            raise ChangelogError(f"CHANGELOG.md already has a section for version {version}")

    if UNRELEASED_HEADING not in changelog_lines:
        raise ChangelogError(f"CHANGELOG.md has no '{UNRELEASED_HEADING}' heading")

    unreleased_link_index: int | None = None
    for line_index, line in enumerate(changelog_lines):
        if line.startswith(UNRELEASED_LINK_PREFIX):
            unreleased_link_index = line_index
            break

    if unreleased_link_index is None:
        raise ChangelogError("CHANGELOG.md has no '[Unreleased]:' link")

    unreleased_url = changelog_lines[unreleased_link_index].removeprefix(UNRELEASED_LINK_PREFIX)
    unreleased_link, version_link = build_release_links(unreleased_url, version)
    changelog_lines[unreleased_link_index] = unreleased_link
    changelog_lines.insert(unreleased_link_index + 1, version_link)

    # The new section goes directly below the Unreleased heading, above the previous release
    heading_index = changelog_lines.index(UNRELEASED_HEADING)
    lines_through_heading = changelog_lines[: heading_index + 1]
    lines_after_heading = changelog_lines[heading_index + 1 :]
    section_lines = render_release_section(version, release_date, entries_by_category)
    updated_lines = [*lines_through_heading, "", *section_lines, *lines_after_heading]

    updated_changelog = "\n".join(updated_lines)
    return updated_changelog + "\n"


def read_fragments(changes_dir: Path) -> tuple[dict[str, list[str]], list[Path]]:
    """Read every fragment under the changes directory.

    Args:
        changes_dir (Path): The directory holding one subdirectory of fragments per branch.

    Returns:
        tuple[dict[str, list[str]], list[Path]]: Entries keyed by category stem, and the fragment
            directories that were read.

    Raises:
        ChangelogError: If a fragment file is not Markdown, has an unknown category, or contains an
            invalid entry.
    """
    entries_by_category: dict[str, list[str]] = {}
    fragment_dirs: list[Path] = []

    # Sorting by branch directory keeps the output deterministic across platforms
    for fragment_dir in sorted(changes_dir.iterdir()):
        if not fragment_dir.is_dir():
            continue

        for fragment_path in sorted(fragment_dir.iterdir()):
            if fragment_path.suffix != ".md":
                raise ChangelogError(f"{fragment_path}: fragment files must be Markdown files")

            category = fragment_path.stem
            if category not in CATEGORY_HEADINGS:
                known_categories = ", ".join(CATEGORY_HEADINGS)
                raise ChangelogError(
                    f"{fragment_path}: unknown category, expected {known_categories}"
                )

            fragment_text = fragment_path.read_text(encoding="utf-8")
            fragment_entries = parse_fragment_entries(fragment_text, str(fragment_path))
            category_entries = entries_by_category.setdefault(category, [])
            category_entries.extend(fragment_entries)

        fragment_dirs.append(fragment_dir)

    return entries_by_category, fragment_dirs


def read_project_version(pyproject_path: Path) -> str:
    """Read the project version from pyproject.toml.

    Args:
        pyproject_path (Path): The path to pyproject.toml.

    Returns:
        str: The value of `project.version`.
    """
    pyproject: dict[str, Any] = {}
    with pyproject_path.open("rb") as pyproject_file:
        pyproject = tomllib.load(pyproject_file)

    return pyproject["project"]["version"]


def read_current_branch(repository_root: Path) -> str:
    """Read the name of the branch that is currently checked out.

    Args:
        repository_root (Path): The root of the repository.

    Returns:
        str: The short branch name, such as "feature/34-auth".

    Raises:
        ChangelogError: If HEAD is detached or the repository has no branch checked out.
    """
    git_result = subprocess.run(
        ["git", "symbolic-ref", "--short", "-q", "HEAD"],  # noqa: S607
        cwd=repository_root,
        capture_output=True,
        text=True,
        check=False,
    )
    if git_result.returncode != 0:
        raise ChangelogError("not on a branch, so there is no fragment directory to add to")

    branch_name = git_result.stdout.strip()
    if len(branch_name) == 0:
        raise ChangelogError("not on a branch, so there is no fragment directory to add to")

    return branch_name


def append_to_branch_fragment(
    repository_root: Path, branch_name: str, category: str, message: str
) -> Path:
    """Append an entry to a branch's fragment file, creating the directory and file as needed.

    Args:
        repository_root (Path): The root of the repository.
        branch_name (str): The branch the entry belongs to.
        category (str): The category stem, such as "added".
        message (str): The entry text, with or without the leading "- ".

    Returns:
        Path: The fragment file the entry was added to.

    Raises:
        ChangelogError: If the category is unknown or the message is not a single non-empty line.
    """
    if category not in CATEGORY_HEADINGS:
        known_categories = ", ".join(CATEGORY_HEADINGS)
        raise ChangelogError(f"unknown category {category!r}, expected {known_categories}")

    entry = format_entry(message)

    branch_dir_name = fragment_dir_name(branch_name)
    fragment_dir = repository_root / "changes" / branch_dir_name
    fragment_dir.mkdir(parents=True, exist_ok=True)
    fragment_path = fragment_dir / f"{category}.md"

    fragment_text = ""
    if fragment_path.exists():
        fragment_text = fragment_path.read_text(encoding="utf-8")

    updated_fragment = append_entry(fragment_text, entry)
    fragment_path.write_text(updated_fragment, encoding="utf-8", newline="\n")

    return fragment_path


def compile_changelog(repository_root: Path, release_date: date) -> str:
    """Compile the fragments into CHANGELOG.md and delete them once the changelog is written.

    Args:
        repository_root (Path): The root of the repository.
        release_date (date): The date recorded for the release.

    Returns:
        str: The version that was compiled.

    Raises:
        ChangelogError: If there are no fragments or any input is not in the expected format.
    """
    version = read_project_version(repository_root / "pyproject.toml")
    entries_by_category, fragment_dirs = read_fragments(repository_root / "changes")

    entry_count = 0
    for category_entries in entries_by_category.values():
        entry_count += len(category_entries)

    if entry_count == 0:
        raise ChangelogError("no changelog fragments found under changes/")

    changelog_path = repository_root / "CHANGELOG.md"
    changelog_text = changelog_path.read_text(encoding="utf-8")
    updated_changelog = insert_release(changelog_text, version, release_date, entries_by_category)
    changelog_path.write_text(updated_changelog, encoding="utf-8", newline="\n")

    for fragment_dir in fragment_dirs:
        shutil.rmtree(fragment_dir)

    return version


def parse_category_argument(value: str) -> str:
    """Resolve a category argument for argparse, which reports any error as a usage error.

    Args:
        value (str): The category name or prefix given on the command line.

    Returns:
        str: The matching category stem.

    Raises:
        argparse.ArgumentTypeError: If the value matches no category or more than one.
    """
    categories = list(CATEGORY_HEADINGS)
    try:
        return resolve_category_prefix(value, categories)
    except ChangelogError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for the append and compile commands.

    Returns:
        argparse.ArgumentParser: The configured parser.
    """
    parser = argparse.ArgumentParser(description="Manage the changelog fragments under changes/.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    category_names = ", ".join(CATEGORY_HEADINGS)
    append_parser = subparsers.add_parser("append", help="append an entry for the current branch")
    append_parser.add_argument(
        "category",
        type=parse_category_argument,
        help=f"one of {category_names}, or any unique prefix such as 'a' for added",
    )
    append_parser.add_argument(
        "message", help="a single-line entry, with or without the leading '- '"
    )

    subparsers.add_parser("compile", help="compile every fragment into a new CHANGELOG.md section")

    return parser


def run_append(repository_root: Path, category: str, message: str) -> int:
    branch_name = read_current_branch(repository_root)
    fragment_path = append_to_branch_fragment(repository_root, branch_name, category, message)

    relative_path = fragment_path.relative_to(repository_root).as_posix()
    print(f"Appended an entry to {relative_path}.")
    return 0


def run_compile(repository_root: Path) -> int:
    version = compile_changelog(repository_root, date.today())

    print(f"Compiled changelog fragments into CHANGELOG.md for version {version}.")
    return 0


def main() -> int:
    repository_root = Path(__file__).resolve().parent.parent

    parser = build_parser()
    arguments = parser.parse_args()

    try:
        if arguments.command == "append":
            return run_append(repository_root, arguments.category, arguments.message)

        # The only other command is "compile" which is guaranteed by argparse
        return run_compile(repository_root)
    except ChangelogError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())


__all__ = [
    "CATEGORY_HEADINGS",
    "ChangelogError",
    "resolve_category_prefix",
    "fragment_dir_name",
    "format_entry",
    "append_entry",
    "parse_fragment_entries",
    "render_release_section",
    "build_release_links",
    "insert_release",
    "read_fragments",
    "read_current_branch",
    "append_to_branch_fragment",
    "compile_changelog",
]
