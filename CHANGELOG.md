# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.3.0] - 2026-12-29

### Changed

- Moved the comment rules from the Python instructions into the Copilot instructions, so they cover configuration and workflow files too, and added that comments only explain what the code doesn't make clear and stay trailing in dense sections when they fit.
- Changed CI to run pyright and the tests on both Python 3.12, the oldest supported version, and 3.14, the newest release, and moved pyright from the Lint job into those checks so each version is type checked against its own standard library.
- Changed pyright to report deprecated APIs as errors and pytest to fail on warnings, so code that would break on a newer Python is caught in CI rather than only shown in the editor.

## [1.2.0] - 2026-12-28

### Added

- Added comment placement rules to the Python instructions, covering blank lines before group labels and when to use trailing comments.
- Added Repository Layout and Checks sections to the README, covering what each top-level folder holds and the commands CI runs.
- Added the GitHub CLI to the required software in the README, since the release process uses it.

### Changed

- Pointed the Copilot instructions at the README's Checks section instead of repeating the commands, so the README is the one list of checks.
- Changed the README checklist for new projects into a table, and added the `description`, the `carrnexa.app_name` imports, the CLI help text and its test, and the Copilot instructions that were missing from it, with the checks to run once the updates are made.
- Added a review checklist and a check that the release branch contains the current `main` to the release process, and changed it to tag the merge commit by its SHA after confirming it matches the release branch.
- Rewrote the release process around a release branch, pull request, and draft release, since `main` only accepts pull requests, with the tag created on the merge commit and a note on immutable releases.

### Removed

- Removed PowerShell 7 from the required software, since no documented command needs it.

### Security

- Pinned the GitHub Actions in the CI workflow to commit SHAs, with the version in a comment for Dependabot to keep updated, so a moved or compromised tag cannot change what CI runs.

## [1.1.0] - 2026-12-27

### Added

- Added a Dependabot configuration that opens grouped monthly update pull requests for uv dependencies, GitHub Actions, and pre-commit hooks.
- Added markdownlint-cli2 to pre-commit, using the same `.markdownlint.jsonc` rules as the VS Code extension.
- Added an `invisible-characters` pre-commit hook that reports invisible characters and replaces spaces other than the ASCII space in every text file, while allowing tabs, line endings, and emoji sequences.
- Added Prettier and taplo pre-commit hooks, so JSON, YAML, JavaScript, and TOML formatting is checked at commit time and not only on save in VS Code.
- Added a VS Code section to the README covering workspace trust and recommended extensions, and noted that the first commit takes longer while hook tools install.
- Added a CI workflow that runs pre-commit and the test suite on Linux and Windows for every push to `main` and every pull request.
- Added `pyright` as a dev dependency and a type check step in CI, so type errors are caught outside VS Code.
- Added a `.python-version` file pinning development and CI to Python 3.12, the oldest supported version, so newer local interpreters are not picked up by accident.

### Changed

- Expanded the README checklist for new projects to cover resetting `CHANGELOG.md`, the `changes/` fragments, and the project version, with an example of the reset changelog.
- Renamed the `Breaking Changes` changelog heading to `Breaking`, matching the single-word headings of the other categories.
- Changed markdownlint to report undefined shortcut reference links, ignoring task list checkboxes and GitHub alerts such as `[!NOTE]`.
- Changed VS Code to leave reference link checks to markdownlint and to stop highlighting ambiguous characters in Markdown, so typographic punctuation and math symbols are no longer flagged.
- Moved the TOML formatting settings from `.vscode/settings.json` into `.taplo.toml`, so VS Code and the taplo hook use the same settings.
- Pinned the Node.js version used by pre-commit hooks to the current LTS release and upgraded `nodeenv`, so a new Node.js prerelease can no longer break hook installs.
- Changed the markdownlint pre-commit hook to fix what it can, matching the other formatting hooks, so only problems that need a person block the commit.
- Linked the commit message instructions from the Copilot instructions, so agents follow the same message style as VS Code commit message generation.
- Changed the Ruff pre-commit hooks to run the Ruff locked in `uv.lock`, so pre-commit, the terminal, and VS Code always use the same version, and upgraded Ruff to 0.17.8.

### Removed

- Removed the JSONC file association for `*.manifest` files, since those are XML.

### Fixed

- Fixed Prettier adding trailing commas to JSON, JSONC, `.code-snippets`, and `.code-workspace` files.
- Fixed the commit message hook treating numbers in branch names such as `run/2026-12-27` as GitHub issues. It now only recognizes the branch names GitHub and Jira create from an issue, so hand-named branches such as `feature/34-add-v2-api` are no longer prefixed.

### Security

- Upgraded `filelock` and `virtualenv` in `uv.lock` to versions that fix the vulnerabilities Dependabot reported in them.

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

### Breaking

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

[Unreleased]: https://github.com/carrnexa/template-python-cli/compare/v1.3.0...HEAD
[1.3.0]: https://github.com/carrnexa/template-python-cli/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/carrnexa/template-python-cli/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/carrnexa/template-python-cli/compare/v1.0.3...v1.1.0
[1.0.3]: https://github.com/carrnexa/template-python-cli/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/carrnexa/template-python-cli/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/carrnexa/template-python-cli/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/carrnexa/template-python-cli/compare/v0.2.0...v1.0.0
[0.2.0]: https://github.com/carrnexa/template-python-cli/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/carrnexa/template-python-cli/releases/tag/v0.1.0
