from datetime import date
from pathlib import Path

import changelog
import pytest
from changelog import ChangelogError

RELEASE_DATE = date(2026, 12, 15)
REPOSITORY_URL = "https://github.com/carrnexa/example"

EXISTING_CHANGELOG = f"""# Changelog

## [Unreleased]

## [1.0.0] - 2026-01-01

### Added

- Added the first feature.

[Unreleased]: {REPOSITORY_URL}/compare/v1.0.0...HEAD
[1.0.0]: {REPOSITORY_URL}/releases/tag/v1.0.0
"""

FIRST_RELEASE_CHANGELOG = f"""# Changelog

## [Unreleased]

[Unreleased]: {REPOSITORY_URL}/commits/main
"""


def test_parse_fragment_entries_rejects_non_bullet_lines() -> None:
    with pytest.raises(ChangelogError, match=r"added\.md:2:"):
        changelog.parse_fragment_entries("- Added a flag.\nAdded another flag.\n", "added.md")


def test_insert_release_orders_categories_and_skips_empty_ones() -> None:
    entries_by_category = {
        "fixed": ["- Fixed a crash."],
        "breaking": ["- Removed the `--legacy` flag."],
        "changed": [],
    }

    updated_changelog = changelog.insert_release(
        EXISTING_CHANGELOG, "1.1.0", RELEASE_DATE, entries_by_category
    )

    expected_section = (
        "## [Unreleased]\n\n"
        "## [1.1.0] - 2026-12-15\n\n"
        "### Breaking Changes\n\n"
        "- Removed the `--legacy` flag.\n\n"
        "### Fixed\n\n"
        "- Fixed a crash.\n\n"
        "## [1.0.0] - 2026-01-01\n"
    )
    assert expected_section in updated_changelog
    assert "### Changed" not in updated_changelog


def test_insert_release_compares_against_previous_release() -> None:
    updated_changelog = changelog.insert_release(
        EXISTING_CHANGELOG, "1.1.0", RELEASE_DATE, {"added": ["- Added a flag."]}
    )

    expected_links = (
        f"[Unreleased]: {REPOSITORY_URL}/compare/v1.1.0...HEAD\n"
        f"[1.1.0]: {REPOSITORY_URL}/compare/v1.0.0...v1.1.0\n"
        f"[1.0.0]: {REPOSITORY_URL}/releases/tag/v1.0.0\n"
    )
    assert updated_changelog.endswith(expected_links)


def test_insert_release_links_first_release_to_its_tag() -> None:
    updated_changelog = changelog.insert_release(
        FIRST_RELEASE_CHANGELOG, "0.1.0", RELEASE_DATE, {"added": ["- Added the CLI."]}
    )

    expected_links = (
        f"[Unreleased]: {REPOSITORY_URL}/compare/v0.1.0...HEAD\n"
        f"[0.1.0]: {REPOSITORY_URL}/releases/tag/v0.1.0\n"
    )
    assert updated_changelog.endswith(expected_links)


def test_insert_release_rejects_existing_version() -> None:
    with pytest.raises(ChangelogError, match="already has a section"):
        changelog.insert_release(
            EXISTING_CHANGELOG, "1.0.0", RELEASE_DATE, {"added": ["- Added a flag."]}
        )


def test_insert_release_rejects_missing_unreleased_link() -> None:
    changelog_without_links = "# Changelog\n\n## [Unreleased]\n"

    with pytest.raises(ChangelogError, match=r"no '\[Unreleased\]:' link"):
        changelog.insert_release(
            changelog_without_links, "0.1.0", RELEASE_DATE, {"added": ["- Added a flag."]}
        )


def test_read_fragments_rejects_unknown_categories(tmp_path: Path) -> None:
    fragment_dir = tmp_path / "feature-config"
    fragment_dir.mkdir()
    (fragment_dir / "improved.md").write_text("- Improved something.\n", encoding="utf-8")

    with pytest.raises(ChangelogError, match="unknown category"):
        changelog.read_fragments(tmp_path)


def write_repository(repository_root: Path, changelog_text: str) -> Path:
    (repository_root / "pyproject.toml").write_text(
        '[project]\nname = "example"\nversion = "1.1.0"\n', encoding="utf-8"
    )
    (repository_root / "CHANGELOG.md").write_text(changelog_text, encoding="utf-8")
    changes_dir = repository_root / "changes"
    changes_dir.mkdir()
    (changes_dir / ".gitkeep").write_text("", encoding="utf-8")
    return changes_dir


def test_compile_changelog_writes_release_and_deletes_fragments(tmp_path: Path) -> None:
    changes_dir = write_repository(tmp_path, EXISTING_CHANGELOG)
    for branch_name, entry in [("feature-b", "- Added b."), ("feature-a", "- Added a.")]:
        fragment_dir = changes_dir / branch_name
        fragment_dir.mkdir()
        (fragment_dir / "added.md").write_text(f"{entry}\n", encoding="utf-8")

    version = changelog.compile_changelog(tmp_path, RELEASE_DATE)

    changelog_text = (tmp_path / "CHANGELOG.md").read_text(encoding="utf-8")
    remaining_entries = sorted(path.name for path in changes_dir.iterdir())
    assert version == "1.1.0"
    assert "## [1.1.0] - 2026-12-15\n\n### Added\n\n- Added a.\n- Added b.\n" in changelog_text
    assert remaining_entries == [".gitkeep"]


def test_compile_changelog_rejects_missing_fragments(tmp_path: Path) -> None:
    write_repository(tmp_path, EXISTING_CHANGELOG)

    with pytest.raises(ChangelogError, match="no changelog fragments"):
        changelog.compile_changelog(tmp_path, RELEASE_DATE)


@pytest.mark.parametrize(
    ("message", "expected_entry"),
    [
        ("Added a flag.", "- Added a flag."),
        ("- Added a flag.", "- Added a flag."),
        ("  Added a flag.  ", "- Added a flag."),
    ],
)
def test_format_entry_adds_exactly_one_prefix(message: str, expected_entry: str) -> None:
    assert changelog.format_entry(message) == expected_entry


@pytest.mark.parametrize(
    ("message", "expected_error"),
    [
        ("   ", "cannot be empty"),
        ("Added a flag.\nAdded another flag.", "single line"),
    ],
)
def test_format_entry_rejects_invalid_messages(message: str, expected_error: str) -> None:
    with pytest.raises(ChangelogError, match=expected_error):
        changelog.format_entry(message)


def test_append_entry_restores_missing_trailing_newline() -> None:
    updated_fragment = changelog.append_entry("- Added a flag.", "- Added another flag.")

    assert updated_fragment == "- Added a flag.\n- Added another flag.\n"


def test_append_to_branch_fragment_creates_fragment_then_appends(tmp_path: Path) -> None:
    changelog.append_to_branch_fragment(tmp_path, "feature/34-auth", "added", "Added a flag.")
    fragment_path = changelog.append_to_branch_fragment(
        tmp_path, "feature/34-auth", "added", "- Added another."
    )

    fragment_text = fragment_path.read_text(encoding="utf-8")
    assert fragment_path == tmp_path / "changes" / "feature-34-auth" / "added.md"
    assert fragment_text == "- Added a flag.\n- Added another.\n"


def test_append_to_branch_fragment_rejects_unknown_categories(tmp_path: Path) -> None:
    with pytest.raises(ChangelogError, match="unknown category"):
        changelog.append_to_branch_fragment(
            tmp_path, "feature/34-auth", "improved", "Improved something."
        )


def test_every_category_has_a_unique_single_letter_shortcut() -> None:
    categories = list(changelog.CATEGORY_HEADINGS)

    for category in categories:
        assert changelog.resolve_category_prefix(category[0], categories) == category


@pytest.mark.parametrize("prefix", ["added", "add", "a", "ADD", " a "])
def test_resolve_category_prefix_accepts_names_and_prefixes_in_any_case(prefix: str) -> None:
    categories = list(changelog.CATEGORY_HEADINGS)

    assert changelog.resolve_category_prefix(prefix, categories) == "added"


@pytest.mark.parametrize("prefix", ["improved", "addedx", ""])
def test_resolve_category_prefix_rejects_unknown_and_empty_prefixes(prefix: str) -> None:
    categories = list(changelog.CATEGORY_HEADINGS)

    with pytest.raises(ChangelogError, match="does not match a category"):
        changelog.resolve_category_prefix(prefix, categories)


def test_resolve_category_prefix_rejects_ambiguous_prefixes_but_prefers_exact_names() -> None:
    categories = ["deprecated", "documentation", "doc", "docs"]

    with pytest.raises(
        ChangelogError, match="could mean deprecated or documentation or doc or docs"
    ):
        changelog.resolve_category_prefix("d", categories)
    assert changelog.resolve_category_prefix("doc", categories) == "doc"
