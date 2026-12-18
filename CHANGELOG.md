# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.3] - 2026-12-17

### Added

- Added additional python instructions to declare enums before constants and define instance attributes at the top of a class

## [1.0.2] - 2026-12-17

### Removed

- Removed the PowerShell extension from the recommended VS Code extensions, since the template has no PowerShell scripts.
- Removed `.prettierignore`, since Prettier already skips files listed in `.gitignore` and has no parser for Python files.

## [1.0.1] - 2026-12-16

### Added

- Added python instructions file for AI support

### Changed

- Simplified the commit instructions file to just a few lines and aligned with actual suage
- Populated copilot instructions with basic project context and rules that might not be obvious

## [1.0.0] - 2026-12-16

### Breaking Changes

- Replaced the manually copied `hooks/post-commit` script with a `prepare-commit-msg` hook managed by pre-commit, so existing clones need to delete `.git/hooks/post-commit` and rerun `uv run pre-commit install`.
- Changed the commit message prefix for GitHub issue numbers from `#123:` to `GH-123:` since Git can strip commit message lines that start with `#`.
- Added a `.gitattributes` file that tracks images, documents, archives, and data files with Git LFS, so contributors now need Git LFS installed and set up with `git lfs install`.
- Normalized text files to LF line endings through `.gitattributes`, except `.bat` and `.cmd` files, which keep CRLF.

### Added

- Added `scripts/changelog.py` with an `append` command that records changelog fragments for the current branch under `changes/` and a `compile` command that turns them into a new `CHANGELOG.md` release section.
- Added a release process guide at `docs/release-process.md` covering versioning, changelog fragments, and publishing a release.
- Added tests for the commit message hook and the changelog script.
- Added EditorConfig and Markdown Preview Enhanced to the recommended VS Code extensions.

### Changed

- Rewrote the README with a required software table, instructions for generating a new project from the template, updated Git hook setup, and a references section.
- Updated the package description and root CLI help text to `A CarrNexa Python CLI.` so generated projects start from neutral wording.
- Changed the commit message hook to skip merge and squash commits.
- Lowered the commit size limit for files not tracked by Git LFS from 1000 KB to 500 KB.
- Switched the VS Code Markdown formatter from Prettier to markdownlint so tables are no longer padded, and expanded the markdownlint rules to enforce consistent heading, list, emphasis, code, and table styles.
- Moved the Pyright configuration from VS Code settings into `pyproject.toml` and set the Ruff extension to prefer the repository configuration, so the editor and command line use the same settings.
- Configured pytest to import tests by path and to add the `hooks` and `scripts` directories to the import path.
- Set XML files to a 2-space indent in EditorConfig to match JSON and YAML.
- Enabled trimming of trailing whitespace in the VS Code workspace settings.
- Excluded every JSON file under `.vscode/` from the `check-json` hook since VS Code allows comments in them.

### Removed

- Removed the `logs/` entry from `.gitignore` until logging is reintroduced.
- Removed redundant VS Code file associations and Prettier indentation settings now that EditorConfig provides them.

### Fixed

- Fixed the commit message hook picking up version numbers and other digits in branch names such as `release/v1.6.0` or `feature/add-v2-api` as issue references.

## [0.2.0] - 2026-08-08

### Added

- Added a Keep a Changelog file for template release notes.
- Added shared repository configuration for EditorConfig, Markdownlint, and Prettier.
- Added VS Code file association support so `LICENSE` files open as plain text.
- Added a split CLI smoke-test suite under `tests/cli` covering root help output and example command success and failure flows.
- Added a shared `ExitCode` enum for success, failure, and usage-oriented CLI outcomes.

### Changed

- Updated the project author email in package metadata.
- Simplified editor-specific workspace settings by moving formatting and linting defaults into repository-level config files.
- The example fail path now exits with an explicit CLI failure code instead of surfacing an unhandled exception.
- Simplified the bundled example command behavior and output for clearer CLI smoke testing.

### Removed

- Removed the bundled logging utilities and the root CLI logging callback.
- Removed the direct `colorama` dependency now that the template no longer ships logging utilities.

## [0.1.0] - 2026-07-26

### Added

- Added XML formatter support and updated the recommended VS Code extensions for XML-oriented work.
- Added the `carrnexa.app_name` namespace package layout and a module entrypoint for `python -m carrnexa.app_name`.

### Changed

- Refocused the template around CarrNexa ownership, naming, and package structure.
- Updated project metadata and build configuration to the org-specific template implementation.
- Refreshed the README and lockfile to match the renamed package and new project layout.

[Unreleased]: https://github.com/carrnexa/template-python-cli/compare/v1.0.3...HEAD
[1.0.3]: https://github.com/carrnexa/template-python-cli/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/carrnexa/template-python-cli/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/carrnexa/template-python-cli/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/carrnexa/template-python-cli/compare/v0.2.0...v1.0.0
[0.2.0]: https://github.com/carrnexa/template-python-cli/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/carrnexa/template-python-cli/releases/tag/v0.1.0
