# Copilot Instructions

## Project Context

- The package lives in `src/carrnexa/app_name/` under the `carrnexa` namespace. `cli/main.py` builds the root Typer app, each subcommand has its own module in `cli/`, and `cli/exit_codes.py` defines the exit codes.
- `hooks/` and `scripts/` hold repository tooling rather than package code. They are tested under `tests/` like the package.
- Before considering a change done, run the checks in the README's [Checks](../README.md#checks) section.
- Record user-facing changes with `uv run python scripts/changelog.py append <category> '<entry>'`. See [release-process.md](../docs/release-process.md) for the categories and entry style.
- Python conventions live in [python.instructions.md](instructions/python.instructions.md).
- Commit message conventions live in [commit-instructions.md](commit-instructions.md).

## Comments

These rules apply to every file type, including configuration and workflow files.

- Comment only what the code can't say on its own, such as a reason, a constraint, or a nuance that isn't obvious. Don't comment what a line or setting already makes clear.
- Use trailing comments for dense, parallel lines such as config tables, or for a line that already sits under a group label. In a dense section, put a comment on its own line above the code, with no blank line before it, only when it doesn't fit trailing within 100 columns. Elsewhere, put comments on their own line above the code.
- Put a blank line before a comment that labels a group, unless it starts a block or directly follows a docstring. A comment that explains a single line stays directly above that line, attached to its group.
- Single-sentence comments start with a capital letter and have no trailing period. Comments with more than one sentence use full punctuation.
- Wrap comments at 100 columns, since formatters only wrap code. Text that can't break cleanly, such as URLs and string literals, may run past the limit.

## Documentation

- Do not hard-wrap Markdown. Write each paragraph or list item as one line.
