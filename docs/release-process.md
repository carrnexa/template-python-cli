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

`main` only accepts changes through pull requests, so a release is prepared on its own branch and merged like any other change. The tag is created on the merge commit once the pull request is merged, and the GitHub release stays a draft until then, so nothing permanent happens before the release has been reviewed. Building the files and publishing the release are manual until a tag-triggered release workflow is added.

Run the commands from the repository root.

1. Create a release branch from an up-to-date `main` branch:

    ```bash
    git switch main
    git pull --ff-only
    git switch -c release/vX.Y.Z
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

5. Commit the release, push the branch, and open a pull request:

    ```bash
    git add pyproject.toml uv.lock CHANGELOG.md changes
    git commit -m "Prepare release vX.Y.Z"
    git push -u origin release/vX.Y.Z
    gh pr create --base main --title "Prepare release vX.Y.Z" --body "Bumps the version to X.Y.Z and compiles the changelog fragments into CHANGELOG.md."
    ```

6. Copy the new `CHANGELOG.md` section, without its heading, into a temporary `release-notes.md` file. Then build the source distribution and wheel and create a draft release with them:

    ```bash
    uv build --clear
    gh release create vX.Y.Z --draft --title "vX.Y.Z" --notes-file release-notes.md dist/*.whl dist/*.tar.gz
    ```

    A draft release has no tag yet. Its tag is created when it is published in step 8. Delete `release-notes.md` once the draft exists, and review the draft on GitHub alongside the pull request.

7. Once CI passes and the release has been reviewed, merge the pull request and update `main`:

    ```bash
    gh pr merge --merge --delete-branch
    git switch main
    git pull --ff-only
    ```

    The merge commit contains the same files as the release commit the draft was built from, so the attached files still match.

8. Tag the merge commit, push the tag, and publish the draft:

    ```bash
    git tag -a vX.Y.Z -m "Release vX.Y.Z"
    git push origin vX.Y.Z
    gh release edit vX.Y.Z --draft=false --latest
    ```

    Pushing the annotated tag before publishing means GitHub uses it rather than creating a lightweight tag when the release is published.

9. If the package is distributed through a package index such as PyPI, publish the same files there. For PyPI, use [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) once the project and repository are configured for it, since it uses short-lived credentials from GitHub instead of a long-lived API token.

## Fixing a Published Release

Releases are immutable once published. GitHub locks the tag and the attached files and adds a signed release attestation that `gh release verify vX.Y.Z` checks. Fix any problem through normal development and publish a new patch version instead.

Until it is published, a draft release can be edited or deleted freely. If the release pull request needs changes, push them to the release branch, then rebuild the files and replace the draft's assets before merging.
