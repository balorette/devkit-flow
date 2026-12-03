#!/usr/bin/env python3
"""Guard: VERSION, the migrations heading, the changelog, and a tag agree.

Nothing outside the repo could pin a pack version, and nothing checked that
the three in-repo names for the current version still named the same thing.
`pack/MIGRATIONS.md` is the seeded-file upgrade guide. `CHANGELOG.md` is the
user-facing history. `VERSION` is what `install.sh` stamps.

The check has two halves, so a bump can land before its tag exists.

  ON EVERY RUN     `VERSION` equals the newest `## x.y.z` heading in
                   `pack/MIGRATIONS.md`, and the first `##` heading in
                   `CHANGELOG.md` starts with that same version.
                   Non-version headings at the top of `MIGRATIONS.md`
                   (`How to apply`, `How entries are written`) are not
                   version headings. The changelog has no such headings.
                   Its first `##` line is the version.

  ON A TAG PUSH    When `GITHUB_REF` is `refs/tags/vX.Y.Z`, that version
                   equals `VERSION`. A branch push, including `main` after
                   the bump and before the tag, does not read a tag.
                   The workflow runs this suite on `v*` tag pushes.

Stdlib only, matching the pack's own no-dependency posture.

Run:
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = REPO_ROOT / "VERSION"
MIGRATIONS = REPO_ROOT / "pack" / "MIGRATIONS.md"
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

# A version heading is a line of its own. `## 0.14.1` matches. `## 0.1` does
# not match inside `## 0.14.1`, and `## How to apply` is not a version.
MIGRATION_VERSION = re.compile(r"^##\s+(\d+\.\d+\.\d+)\s*$", re.MULTILINE)
FIRST_CHANGELOG_H2 = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
VERSION_PREFIX = re.compile(r"^(\d+\.\d+\.\d+)\b")
TAG_REF = re.compile(r"^refs/tags/v?(\d+\.\d+\.\d+)$")


def read_version() -> str:
    return VERSION_FILE.read_text(encoding="utf-8").strip()


def migrations_top_version(text: str) -> str | None:
    """The newest version section. The file lists versions newest first."""
    match = MIGRATION_VERSION.search(text)
    return match.group(1) if match else None


def changelog_latest_version(text: str) -> str | None:
    """The first `##` heading, when it starts with a version.

    `## 0.14.1 (Unreleased)` counts. A non-version first heading does not.
    The changelog must start with the version, so a later heading cannot
    stand in for a missing one.
    """
    match = FIRST_CHANGELOG_H2.search(text)
    if not match:
        return None
    version = VERSION_PREFIX.match(match.group(1).strip())
    return version.group(1) if version else None


def tag_version(github_ref: str) -> tuple[bool, str | None]:
    """Return `(is_tag, version)`.

    `is_tag` is false for a branch or a pull-request ref. `version` is None
    when the ref is a tag whose name is not `vX.Y.Z` or `X.Y.Z`.
    """
    if not github_ref.startswith("refs/tags/"):
        return False, None
    match = TAG_REF.match(github_ref)
    if not match:
        return True, None
    return True, match.group(1)


def agreement_errors(
    version: str,
    migrations_text: str,
    changelog_text: str,
    github_ref: str = "",
) -> list[str]:
    errors: list[str] = []
    migrations_version = migrations_top_version(migrations_text)
    changelog_version = changelog_latest_version(changelog_text)
    if migrations_version != version:
        errors.append(
            f"VERSION is {version!r} but the top version heading in "
            f"pack/MIGRATIONS.md is {migrations_version!r}"
        )
    if changelog_version != version:
        errors.append(
            f"VERSION is {version!r} but the latest CHANGELOG.md heading "
            f"is {changelog_version!r}"
        )
    is_tag, tagged = tag_version(github_ref)
    if is_tag and tagged != version:
        errors.append(
            f"tag ref {github_ref!r} is {tagged!r} but VERSION is {version!r}"
        )
    return errors


class TestVersionParsing(unittest.TestCase):
    def test_migrations_skip_the_how_to_headings(self):
        text = "# Migrations\n\n## How to apply\n\n## How entries are written\n\n## 0.14.1\n\n## 0.14.0\n"
        self.assertEqual(migrations_top_version(text), "0.14.1")

    def test_migrations_do_not_match_a_version_substring(self):
        text = "## 0.14.1\n"
        self.assertIsNone(migrations_top_version("## 0.1\n"))
        self.assertEqual(migrations_top_version(text), "0.14.1")

    def test_changelog_unreleased_heading_is_that_version(self):
        text = "# Changelog\n\nIntro.\n\n## 0.14.1 (Unreleased)\n\n- A line.\n\n## 0.14.0\n"
        self.assertEqual(changelog_latest_version(text), "0.14.1")

    def test_changelog_rejects_a_non_version_first_heading(self):
        text = "# Changelog\n\n## Notes\n\n## 0.14.1 (Unreleased)\n"
        self.assertIsNone(changelog_latest_version(text))

    def test_tag_ref_strips_a_single_v(self):
        self.assertEqual(tag_version("refs/tags/v0.14.1"), (True, "0.14.1"))
        self.assertEqual(tag_version("refs/tags/0.14.1"), (True, "0.14.1"))

    def test_branch_and_pull_refs_are_not_tags(self):
        self.assertEqual(tag_version("refs/heads/main"), (False, None))
        self.assertEqual(tag_version("refs/pull/24/merge"), (False, None))
        self.assertEqual(tag_version(""), (False, None))

    def test_a_non_version_tag_is_still_a_tag(self):
        self.assertEqual(tag_version("refs/tags/vlatest"), (True, None))


class TestAgreementErrors(unittest.TestCase):
    def test_a_matching_pr_shape_has_no_errors(self):
        errors = agreement_errors(
            "0.14.1",
            "## How to apply\n\n## 0.14.1\n",
            "## 0.14.1 (Unreleased)\n",
            "refs/pull/24/merge",
        )
        self.assertEqual(errors, [])

    def test_main_after_a_bump_does_not_require_a_tag(self):
        errors = agreement_errors(
            "0.14.1",
            "## 0.14.1\n",
            "## 0.14.1 (Unreleased)\n",
            "refs/heads/main",
        )
        self.assertEqual(errors, [])

    def test_migrations_drift_is_an_error(self):
        errors = agreement_errors("0.14.1", "## 0.14.0\n", "## 0.14.1 (Unreleased)\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("MIGRATIONS.md", errors[0])

    def test_a_missing_changelog_heading_is_an_error(self):
        errors = agreement_errors("0.14.1", "## 0.14.1\n", "# Changelog\n\nNo heading yet.\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("CHANGELOG.md", errors[0])

    def test_a_tag_must_equal_version(self):
        errors = agreement_errors(
            "0.14.1",
            "## 0.14.1\n",
            "## 0.14.1 (Unreleased)\n",
            "refs/tags/v0.14.0",
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("tag ref", errors[0])

    def test_a_matching_tag_is_clean(self):
        errors = agreement_errors(
            "0.14.1",
            "## 0.14.1\n",
            "## 0.14.1\n",
            "refs/tags/v0.14.1",
        )
        self.assertEqual(errors, [])


class TestLiveTreeAgrees(unittest.TestCase):
    def test_version_migrations_and_changelog_agree(self):
        errors = agreement_errors(
            read_version(),
            MIGRATIONS.read_text(encoding="utf-8"),
            CHANGELOG.read_text(encoding="utf-8"),
            os.environ.get("GITHUB_REF", ""),
        )
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
