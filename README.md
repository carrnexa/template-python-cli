# Template | Python CLI

CarrNexa's template repository for Python CLI projects.

## Required Software

The following software is required to use this repository:

| Name | Tested Versions | Notes |
| - | :-: | - |
| [Python](https://www.python.org/downloads/) | 3.12.10 | |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | 0.11.24 | |
| [Git](https://git-scm.com/install/) | 2.55.0 | Only needed if cloning or contributing |
| [Git LFS](https://git-lfs.com) | 3.7.1 | Only needed if cloning or contributing |
| [GitHub CLI](https://cli.github.com) | 2.106.1 | Only needed for publishing releases |
| [PowerShell 7](https://learn.microsoft.com/en-us/powershell/scripting/install/install-powershell?view=powershell-7.6) | 7.6.4 | For Windows users only |

> [!NOTE]
> The software versions listed above are known to work with this repository. Other versions may work as well, but it's not guaranteed.

## Using This Template

Generate a new project from this template with one of the following methods:

- **GitHub Web**: Go to [carrnexa/template-python-cli](https://github.com/carrnexa/template-python-cli) on GitHub and click the "Use this template" button in the top right corner.
- **GitHub CLI**: Utilize the GitHub CLI template feature by running:

    ```bash
    gh repo create <new-repo-name> --template carrnexa/template-python-cli --clone
    ```

- **Git Clone**: Create an empty GitHub repository first, then clone the template repository and push it up to your remote.

    ```bash
    git clone git@github.com:carrnexa/template-python-cli.git <new-repo-name>
    cd <new-repo-name>
    git remote set-url origin git@github.com:carrnexa/<new-repo-name>.git
    git push -u origin main
    ```

- **Direct Download**: Create an empty GitHub repository first, then download the template repository as a ZIP file from GitHub, extract it, and push it up to your remote.

    ```bash
    # Assuming the ZIP file has been extracted into the <new-repo-name> directory
    cd <new-repo-name>
    git init
    git branch -M main
    git remote add origin git@github.com:carrnexa/<new-repo-name>.git
    git add .
    git commit -m "Initial commit from template"
    git push -u origin main
    ```

Once generated, update all package-specific values to avoid conflicts with the original template repository. At minimum, this includes:

| File | Values |
| - | - |
| [pyproject.toml](pyproject.toml) | `name`, `description`, and `version` in `[project]`, with `version` reset to the new project's starting version, such as `0.1.0`, plus the URLs in `[project.urls]`, `module-name` in `[tool.uv.build-backend]`, and the entry point in `[project.scripts]` |
| [src/carrnexa/app_name/](src/carrnexa/app_name/) | The directory name, as described in the tip below, and the `carrnexa.app_name` imports inside it |
| [src/carrnexa/app_name/cli/main.py](src/carrnexa/app_name/cli/main.py) | The `help` text of the root Typer app |
| [tests/cli/](tests/cli/) | The `carrnexa.app_name` imports and the expected help text in `test_main.py` |
| [.github/copilot-instructions.md](.github/copilot-instructions.md) | The package path in the project context |
| [CHANGELOG.md](CHANGELOG.md) | Reset to an empty `[Unreleased]` section with no release sections or version links, as shown below |
| [changes/](changes/) | Every fragment directory deleted, with only `.gitkeep` kept |

> [!TIP]
> The `src/carrnexa/app_name/` directory should match the new project name once the namespace prefix is removed and all hyphens are replaced with underscores. For example, if your new project name is `carrnexa-new-project`, the directory should be renamed to `src/carrnexa/new_project/`.

The reset `CHANGELOG.md` keeps the header and points the `[Unreleased]` link at the new repository's commit history. The changelog script turns it into a comparison link when the first release is compiled.

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

[Unreleased]: https://github.com/carrnexa/<new-repo-name>/commits/main
```

After those updates are made, sync the environment so the package is reinstalled under its new name, then run the checks to confirm everything still works:

```bash
uv sync
uv run pre-commit run --all-files
uv run pyright
uv run pytest
```

Then remove this section and update any remaining references below.

## Quickstart

Clone the repository:

```bash
git clone git@github.com:carrnexa/template-python-cli.git
cd template-python-cli
```

Sync all dependencies:

```bash
uv sync
```

View available app commands and their usage:

```bash
# Project Script Usage (Recommended)
uv run app -h
uv run app example -h

# Direct Module Execution
uv run python -m carrnexa.app_name -h
uv run python -m carrnexa.app_name example -h
```

## Using a Virtual Environment

If you don't want to prefix every package-related command with `uv run`, you can activate a Python virtual environment instead.

Some common shell environments and their corresponding activation commands are listed below:

| Shell | Activation Command |
| - | - |
| Bash/Zsh (Linux/macOS) | `source .venv/bin/activate` |
| PowerShell | `.\.venv\Scripts\activate.ps1` |
| Command Prompt | `.\.venv\Scripts\activate.bat` |

Once activated, the quickstart commands simply become:

```bash
app -h
app example -h
```

> [!NOTE]
> Any environment-specific commands shown in a document will be prefixed with `uv run` unless stated otherwise. Doing so ensures compatibility across different operating systems and shell environments.

## Repository Layout

| Path | Purpose |
| - | - |
| [src/carrnexa/app_name/](src/carrnexa/app_name/) | The package, with the Typer app, its subcommands, and exit codes under `cli/` |
| [tests/](tests/) | Tests for the package, hooks, and scripts, in folders that mirror theirs |
| [scripts/](scripts/) | Repository automation, such as the changelog script |
| [hooks/](hooks/) | Git hook scripts run through pre-commit |
| [changes/](changes/) | Changelog fragments for the next release |
| [docs/](docs/) | Process documentation |

## Checks

Run these checks before opening a pull request. CI runs the same commands, with pre-commit and pyright on Linux and the tests on Linux and Windows.

| Command | Runs |
| - | - |
| `uv run pre-commit run --all-files` | Every pre-commit hook, including Ruff, Prettier, taplo, and markdownlint |
| `uv run pyright` | Type checks for the package, tests, hooks, and scripts |
| `uv run pytest` | All tests |

## VS Code

This repository includes workspace settings and recommended extensions for VS Code. When you first open the folder, trust the workspace and install the recommended extensions when prompted, or run **Extensions: Show Recommended Extensions** from the Command Palette. The formatters set in [.vscode/settings.json](.vscode/settings.json) do nothing until their extensions are installed.

## Git Hooks

This repository uses Git hooks to run a series of checks before code is committed and to prefix commit messages with the issue reference from the branch name. The prefix is added for the branch names GitHub and Jira create from an issue: `123-issue-title` becomes `GH-123:`, and `ABC-123-summary` or `feature/ABC-123-summary` becomes `ABC-123:`. Binary and data files are stored with Git LFS (see [.gitattributes](.gitattributes)), and files over 500 KB that are not tracked by LFS are rejected at commit time. If you are contributing to this project, set up Git LFS and the hooks locally by running the following commands:

```bash
git lfs install
uv run pre-commit install
```

The first commit takes a minute or two while pre-commit downloads Node.js and the hook tools. Later commits reuse them.

## References

The following documents provide additional information that may be useful when working on this project:

- [Release Process](docs/release-process.md): Versioning, changelog fragments, and publishing a release

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for more details.
