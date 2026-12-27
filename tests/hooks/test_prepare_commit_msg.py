import prepare_commit_msg
import pytest


@pytest.mark.parametrize(
    ("branch_name", "expected_issue_reference"),
    [
        ("34-add-v2-api", "34"),
        ("34-2fa-support", "34"),
        ("ABC-123-login", "ABC-123"),
        ("feature/ABC-7-config", "ABC-7"),
        ("bugfix/AB2_X-15-crash", "AB2_X-15"),
        ("ABC-123", "ABC-123"),
        ("main", None),
        ("run/2026-12-27", None),
        ("feature/34-add-v2-api", None),
        ("fix/34", None),
        ("feature/add-v2-api", None),
        ("release/v1.6.0", None),
        ("fix/oauth2-ABC-123", None),
        ("fix/abc-123-login", None),
        ("team/feature/ABC-7-config", None),
        ("dependabot/pip/ruff-0.15.21", None),
    ],
)
def test_extract_issue_reference(branch_name: str, expected_issue_reference: str | None) -> None:
    issue_reference = prepare_commit_msg.extract_issue_reference(branch_name)
    assert issue_reference == expected_issue_reference
