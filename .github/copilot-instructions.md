# Copilot Instructions

## Project Context

- The package lives in `src/carrnexa/app_name/` under the `carrnexa` namespace. `cli/main.py` builds the root Typer app, each subcommand has its own module in `cli/`, and `cli/exit_codes.py` defines the exit codes.
- `hooks/` and `scripts/` hold repository tooling rather than package code. They are tested under `tests/` like the package.
- Before considering a change done, run the checks in the README's [Checks](../README.md#checks) section.
- Record user-facing changes with `uv run python scripts/changelog.py append <category> '<entry>'`. See [release-process.md](../docs/release-process.md) for the categories and entry style.
- Python conventions live in [python.instructions.md](instructions/python.instructions.md).
- Commit message conventions live in [commit-instructions.md](commit-instructions.md).

## Documentation

- Do not hard-wrap Markdown. Write each paragraph or list item as one line.
