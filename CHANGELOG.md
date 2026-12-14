# Changelog

This file is the user-facing history of the pack. Seeded-file upgrade steps stay in `pack/MIGRATIONS.md`.

Versions are newest first. The first `##` version heading matches `VERSION`. Mark that heading `Unreleased` until the release tag exists.

`v0.14.0` is the first tag. Older versions are not tagged.

## 0.15.0 (Unreleased)

- Records land with the merge (#16, ADR-0011). `/feature-merge` commits the summary, ledger rows, and ADR changes on the feature branch after the PR opens. The PR then carries them into mainline. Each `gh pr` call takes the PR's repo. When a ledger row stays `partly closed` and its Status changed, landing asks whether the PR closed another part.
- PR-flow closeout verifies the merge and never commits to mainline. Every `in-review` pass checks whether mainline moved. The next `/feature-start` or `/fix` clears the state on its own branch.
- New `/fix` command. A small defect gets a fix lane with its own spec-free path, a `Source:` ref, Gate 1, a contract check at Gate 2, Gate 3, and the same PR flow. `/feature-merge` stops while `Next step` names a contract item.
- New `/record-merge` command. It records a merged PR, or backfills older ones, through a records PR.
- The project state doc is a named artifact in `artifact-locations.md`. `state.md` gains `Lane:` and `Source:`. Its "cleared at" field docs name both flows. See `pack/MIGRATIONS.md`.
- A merged PR flips an ADR from Proposed to `Accepted in #<n>` at landing (#24). The findings ledger Status column starts with one of `open`, `partly closed`, `dormant`, `accepted`, `closed`. An ADR that review reverses reads `Rejected in #<n>`, so landing does not propose it again.
- The `doc-drift-detector` hook knows the fix lane. It stays silent when the edit is not on the active branch.
- `/build`, `/checkpoint`, and `/pr-review` stop when the current branch does not match `Active branch`.
- The STE pin moves to ASD-STE100 Issue 9 in `writing-style.md` and the `ste-writing` skill.

## 0.14.1 (Unreleased)

- #27 (closes #21). `install.sh` names a bad target, warns on a non-git target, and adds `--yes` for a closed stdin.
- #28 (refs #22). The upgrade guide is `docs/upgrade-0.13-to-0.14.md`. The README links to that page.
- The pack is under the MIT License. Copyright Bryan Lorette. The terms are in `LICENSE`.
- This changelog is new. CI checks that `VERSION`, the newest version heading in `pack/MIGRATIONS.md`, and the newest changelog heading agree. On a tag push, CI also checks that `VERSION` equals the tag. A branch push does not require the tag to exist yet.
- The README names the STE writing standard, the `v0.14.0` tag, and the two open process gaps. Install instructions use the clone URL and show how to pin a tag.
- The README and `docs/design/inventory-and-build-order.md` count 5 skills and 8 commands.
- CI uses `actions/checkout@v7` and `actions/setup-python@v7`. Both run on Node 24. Dependabot updates the `github-actions` ecosystem on a weekly schedule.

## 0.14.0

Tagged as `v0.14.0` on `e753d76` ([#17](https://github.com/balorette/devkit-flow/pull/17)).

- Added the `ste-writing` skill and the references `writing-style.md` and `agent-report.md`.
- Acceptance criteria use EARS. RFC 2119 keywords stay in a section named Requirements.
- `pm` and `documenter` point at those references. `/feature-merge` maps the feature summary into `agent-report.md`.
- `CLAUDE.md` gains one paragraph that points at the writing standard. `state.md` did not change.
- The Python 3.9 CI job uses `ubuntu-24.04`.

## 0.13.1

- The installer finds `python3`, `python`, or `py -3`, and it rejects Python 2.
- The installer forces LF on both sides, so a Windows checkout does not put CR into filenames.
- `mark_hook_exec` uses `if`, so a missing hook does not become a silent exit under `set -e`.
- `.gitattributes` forces LF. CI runs the suite on Linux and Windows.
- The installer closing message names the commit that records a fresh install.

## 0.13.0

No seeded-file changes.

- Gate 3 runs again after any accepted finding. The reference `subagent-degraded-mode.md` covers a subagent that does not return.
- Findings can use a `DEG` row. `documenter` checks a claim before it proposes the claim.
- `/feature-merge` reads the merged state from the current branch. A gate rerun amends the recorded summary. `/pr-review` splits its metadata commit. An empty review submission is skipped.
- `/plan` Phase F2 runs again after a blocking conformance finding is resolved.

## 0.12.1

- `/plan` Phase F3 accepts `EXTERNAL` for a symbol the project does not define.
- The `engineer` skill declares the writes it performs and names the commit that carries them.

## 0.12.0

- New specs, plans, and summaries use a date prefix. The slug is not the path.
- `state.md` gains a `Summary:` field. Record the real path when a summary already exists.
- A plan names only symbols that exist, or marks them introduced. The build runs the blocking gates the project records.

## 0.11.0

- `state.md` documents where accepted review findings go. They do not stay in Open questions past merge.
- `Gated baseline` stores the tip before the `state.md` transition commit. The rerun compares content and excludes that file.

## 0.10.0

- `state.md` gains `Gated baseline`. `/feature-merge` uses it to decide whether a rerun needs the gates.
- The Open questions prose for `in-review` shipped in this version. The steps are recorded under 0.11.0. Apply that entry even when you already applied 0.10.0.

## 0.9.0

- `state.md` gains a `PR:` field and the `in-review` phase.
