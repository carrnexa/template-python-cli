# Release Process

This document covers how to publish a new version of this project. Releases are cut from `main` and identified by a version tag. Prototypes and internal tools don't need releases or a changelog, so start following this process with the first version that other people will use.

## Versioning

This project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Choose the next version based on the changes since the last release:

| Bump | When to Use |
| - | - |
| Patch | Backward-compatible bug fixes and small documentation-only updates |
| Minor | Backward-compatible features or meaningful behavior improvements |
| Major | Breaking changes that require users to adjust how they use the project |

## Changelog Fragments

Changes that should appear in the release notes are recorded as fragments under `changes/` during development instead of being written into `CHANGELOG.md` directly. This keeps parallel branches from conflicting in `CHANGELOG.md` and keeps each note next to the change that introduced it.

Each branch gets its own directory named after the branch, with `/` replaced by `-`. Inside it, each category has its own file, and each entry is a single `-` bullet line.

```text
changes/
    fix-34-auth-fails-on-azure/
        fixed.md
    feature-package-config/
        added.md
        changed.md
```

The following categories are available, listed in the order they appear in `CHANGELOG.md`:

| File | Heading | Purpose |
| - | - | - |
| `breaking.md` | Breaking | Incompatible API, CLI flag, or configuration changes |
| `added.md` | Added | New user-facing features or CLI commands |
| `changed.md` | Changed | Changes to existing functionality that remain backward compatible |
| `deprecated.md` | Deprecated | Features or flags that will be removed in a future version |
| `removed.md` | Removed | Features or flags that have been removed |
| `fixed.md` | Fixed | Bug fixes |
| `security.md` | Security | Vulnerability fixes and security updates |

Write each entry as a single past-tense sentence from the user's point of view, and use backticks for commands, flags, and code identifiers. To add one for the current branch, pass its category and text to the changelog script:

```bash
uv run python scripts/changelog.py append added 'Added an `--output-format` option to the root command for JSON and YAML output.'
```

The script creates the branch's directory and category file as needed and adds the leading `-` bullet if it's missing. The category accepts any unique prefix, so `a` works for `added` and `s` for `security`. Wrap the text in single quotes so the shell leaves the backticks alone.

## Publishing a Release

Follow these steps to publish a release. Steps 6 and 7 are manual until a tag-triggered release workflow is added.

1. Start from an up-to-date `main` branch:

    ```bash
    git switch main
    git pull --ff-only
    ```

2. Update the package version with `uv version`, which also keeps `uv.lock` in sync. Use either an explicit version or a Semantic Versioning bump:

    ```bash
    uv version 1.6.0
    uv version --bump minor
    ```

3. Compile the fragments under `changes/` into a new version section in `CHANGELOG.md`:

    ```bash
    uv run python scripts/changelog.py compile
    ```

    The script reads the version from `pyproject.toml`, dates the section with today's date, updates the comparison links at the bottom of the file, and deletes the processed fragment directories. Review the new section before continuing.

4. Run the release checks:

    ```bash
    uv run pre-commit run --all-files
    uv run pyright
    uv run pytest
    ```

5. Commit the release, tag it, and push both:

    ```bash
    git add pyproject.toml uv.lock CHANGELOG.md changes
    git commit -m "Prepare release vX.Y.Z"
    git tag -a vX.Y.Z -m "Release vX.Y.Z"
    git push origin main vX.Y.Z
    ```

6. Build the source distribution and wheel from the tag:

    ```bash
    git checkout --detach vX.Y.Z
    uv build
    ```

7. Create a GitHub release from the tag, using the new `CHANGELOG.md` section as the release notes, and attach the files from `dist/`. If the package is distributed through a package index such as PyPI, publish the same files there. For PyPI, use [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) once the project and repository are configured for it, since it uses short-lived credentials from GitHub instead of a long-lived API token.

## Protected Branches

If `main` requires pull requests, do steps 2 through 5 on a `release/vX.Y.Z` branch without creating the tag, and merge it through a pull request. Then tag the merge commit on `main`, push the tag, and continue with step 6.

## Fixing a Published Release

Once a release has been published, never move, recreate, or force-update its tag. Fix the problem through normal development and publish a new patch version instead.
