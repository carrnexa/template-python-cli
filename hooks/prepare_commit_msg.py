"""Prefix the commit message with the issue reference found in the current branch name."""

import os
import re
import subprocess
import sys
from pathlib import Path

# GitHub's "Create a branch" on an issue names it "<number>-<title>", with no prefix
GITHUB_BRANCH = re.compile(r"^([0-9]+)-")

# Jira's "Create branch" names it "<key>-<summary>", optionally after a type such as "feature/"
JIRA_BRANCH = re.compile(r"^(?:[^/]+/)?([A-Z][A-Z0-9_]+-[0-9]+)(?=-|$)")


def extract_issue_reference(branch_name: str) -> str | None:
    """Return the issue reference from a GitHub or Jira issue branch name.

    Only the branch names those tools generate are recognized, so numbers elsewhere in a branch
    name, such as dates or versions, are not mistaken for issue references.

    Args:
        branch_name (str): The name of the current branch.

    Returns:
        str | None: The GitHub issue number or Jira issue key if found, otherwise None.
    """
    github_match = GITHUB_BRANCH.match(branch_name)
    if github_match is not None:
        return github_match.group(1)

    jira_match = JIRA_BRANCH.match(branch_name)
    if jira_match is not None:
        return jira_match.group(1)

    return None


def main() -> int:
    # Skip commit message modification for merge or squash commits
    if os.environ.get("PRE_COMMIT_COMMIT_MSG_SOURCE") in {"merge", "squash"}:
        return 0

    branch_name = subprocess.run(
        ["git", "symbolic-ref", "--short", "-q", "HEAD"],  # noqa: S607
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()

    issue_reference = extract_issue_reference(branch_name)
    if issue_reference is None:
        return 0

    # Prefix a raw number (GitHub format) with "GH-" instead of "#" since git can strip those lines
    if issue_reference.isdigit():
        issue_reference = f"GH-{issue_reference}"
    commit_message_prefix = f"{issue_reference}: ".encode()

    msg_file = Path(sys.argv[1])
    commit_message = msg_file.read_bytes()
    if not commit_message.startswith(commit_message_prefix):
        msg_file.write_bytes(commit_message_prefix + commit_message)

    return 0


if __name__ == "__main__":
    sys.exit(main())


__all__ = [
    "extract_issue_reference",
]
