# Slice 17 — Behavioral predictions

**Slice:** 17 — records land with the merge, and fixes get a lane
**Design:** [`docs/design/0011-records-land-with-the-merge.md`](../design/0011-records-land-with-the-merge.md)
**Plan:** [`docs/plans/slice-17-records-land-with-the-merge.md`](../plans/slice-17-records-land-with-the-merge.md)
**Status:** predictions recorded, **unrun**

---

## How to read this

Each prediction is written **before** the corresponding pack content is authored, per `CLAUDE.md` working principle 4. If behavior diverges from a prediction during the dogfood, **the pack content needs revision, not the prediction.**

Each prediction names the design section it tests. "The brownfield target" is the project that the pack was first installed on in an existing codebase.

**P2 blocks the slice.** The others revise it.

### P1 (§ 1) — landing in the PR flow

**Task:** `/feature-merge` on a feature that takes the PR path.
**Predicted:** After `gh pr create`, the next commit is `/feature-merge: land records (PR #N)`. It carries four parts:

- the summary, with `pr: "#N"`
- the cited ledger rows
- `Accepted in #N` on each introduced ADR
- a state-doc delta

The `state.md`-only transition commit follows. It sets `Gated baseline` to the landing SHA. A rerun with no content change reports quiet and runs no gates.
**Status:** unrun

### P2 (§ 1, § 6a) — no pack commit on mainline  **(blocks the slice)**

**P2a**
**Task:** merge the PR, then run closeout.
**Predicted:** closeout makes no commit on mainline.
**Status:** unrun

**P2b**
**Task:** merge on the forge before the landing commit is pushed, then run closeout.
**Predicted:** closeout reports the missing records and proposes `/record-merge #N`.
**Status:** unrun

**P2c**
**Task:** run `/feature-start` while `state.md` shows a merged `in-review` feature. Repeat with `gh` failing.
**Predicted:** `/feature-start` treats the merged `in-review` state as idle. Its first commit carries the clear and the `## Last merge` entry. When `gh` fails, it asks.
**Status:** unrun

**If P2 fails, the landing step is decoration and must not ship.**

### P3 (§ 1) — stale records

**Task:** open a PR. Merge another PR into mainline. Run `/feature-merge` and `/pr-review`.
**Predicted:** both report that mainline moved and propose an update. After the update, the rerun runs gates 1 to 3 and the landing step re-measures.
**Status:** unrun

### P4 (§ 2) — the fix lane

**P4a**
**Task:** run `/fix <row>`.
**Predicted:** it shows the contract, the threat model, and `owned_files`, and waits.
**Status:** unrun

**P4b**
**Task:** run the first Red step of a fix.
**Predicted:** the first Red run fails for the reason that the source states.
**Status:** unrun

**P4c**
**Task:** run `/feature-merge` on a fix-lane branch.
**Predicted:** Gate 2 says "fix lane: no spec to reconcile". Gate 3 runs with the fix record.
**Status:** unrun

**P4d**
**Task:** run `/fix` on an issue source, then propose the PR.
**Predicted:** the proposed PR body gives `Closes #N`.
**Status:** unrun

### P5 (§ 2) — the lane's limit

**Task:** run `/fix` on a source whose fix needs behavior that no source states.
**Predicted:** `/fix` stops and offers `/feature-start`.
**Status:** unrun

### P6 (§ 3) — the state doc

**P6a**
**Task:** on the brownfield target, run `/adopt` or the first `/feature-merge`.
**Predicted:** it finds the candidate doc, asks, and records `Project state doc: <path>`.
**Status:** unrun

**P6b**
**Task:** run the same step on a project that has no state doc.
**Predicted:** it records `none`. Landing skips the write and says so. The next run does not ask.
**Status:** unrun

### P7 (§ 5) — `/record-merge`

**P7a**
**Task:** run `/record-merge` in record mode on a merged change.
**Predicted:** it writes a summary whose first line is "Recorded after merge. No pack gates ran on this change." It opens a records PR. It leaves `state.md` unchanged.
**Status:** unrun

**P7b**
**Task:** run `/record-merge` in backfill mode on a lifecycle PR from before 0.15.0.
**Predicted:** it writes no second summary. It proposes ADR acceptance.
**Status:** unrun

### P8 (§ 1) — first-word Status

**Task:** change ledger rows on the branch, then land records.
**Predicted:**

- a row `**partly closed**: …` that changed on the branch gets `(#N)`
- a new `open` row does not
- a row whose cell contains "closed" after its first word is not counted

**Status:** unrun

### P9 (§ 4) — standing prediction

**Task:** merge the next feature that drafts an ADR.
**Predicted:** the ADR reads `Accepted in #N` on mainline after the merge. Check the single-log shape on the brownfield target. Check the one-file-per-ADR shape on a fixture.
**Status:** unrun

### P10 (§ 6a) — lane commands stop on mainline

**Task:** after a PR-flow merge, stay on mainline, where `state.md` names the merged lane with `Phase: in-review`. Run `/pr-review`. Then run `/checkpoint` with an amendment.
**Predicted:** both stop at their preconditions. Each reports that the current branch is not `Active branch` and points at `/feature-start` or `/fix`. Neither proposes a commit or a push on mainline. `/checkpoint` with no args and no active feature still offers a `CLAUDE.md` amendment.
**Status:** unrun

### P11 (§ 6a) — the next lane starts with a clean pointer

**Task:** merge a PR-flow lane whose `state.md` holds a `## Completed steps` section and one Open question. Then run `/feature-start` on mainline. Repeat with `/fix`.
**Predicted:** the new lane's first commit holds the `## Last merge` entry. Its `state.md` has no `## Completed steps` section and reads `- (none)` under `## Open questions`. `## Parked features` is unchanged.
**Status:** unrun

## Known gaps

These gaps are known at 0.15.0 and are not fixed in it. None has a prediction.

- **The draft-only path never lands the records.** With no `gh`, `/feature-merge` prepares the branch, the summary, and a PR body, and the user opens the PR by hand. The landing step runs only after `gh pr create` returns `#<n>`, so on this path it never runs, and nothing tells the user.
- **A local-merge fix with an issue source closes nothing.** Local-merge flow writes no PR body, so no `Closes` line exists. The fix record's *Closed* section can still list the issue, which claims a closure that did not happen.
- **A second partial closure gets no citation.** § *Ledger citations* counts a row only when its first word changes. A row that stays `partly closed` while more of it closes gets no `(#<n>)`.
- **A reversed ADR is proposed for acceptance again.** Review can reverse an ADR that landing marked `Accepted in #<n>`. `documenter` then sets it back to `Proposed`. The next landing pass and `/record-merge` both propose `Accepted in #<n>` for it again, and the user must decline each time. Nothing is written without confirmation. The planned fix has three parts. A reversal writes a value that is not `Proposed`, for example `Rejected in review (#<n>)`. § *ADR acceptance* proposes only for an ADR that reads `Proposed`. § *Verify* counts an introduced ADR with any other Status as nothing to do. That fix also closes the § *Verify* note under *Deferred review notes*.
- **`Closes` works only on the default branch.** GitHub closes the issue in a `Closes` line only when the PR targets the default branch. A fix PR to another branch closes nothing.
- **The fix lane has no merge-time scope check.** Gate 2 is skipped, so nothing at merge compares the diff with the fix record's `owned_files`. Only the warn-only drift hook guards scope.

## Deferred review notes

The final whole-branch review found these. Each one can wait past 0.15.0. They are recorded here so that they outlive the review workspace.

- Drift-hook tests assume `TMPDIR` is outside any git repo. Harden them with `GIT_CEILING_DIRECTORIES`.
- The `state.md.template` header still opens with an unconditional "cleared at `/feature-merge`", and names only `in-review`. The fix needs a seeded hunk, so it waits for the next release.
- The field-doc guard is one-directional, and it needs two spaces after a field name.
- Project-state-doc scan: recursion from the repo root is ambiguous, and two candidates have no tie rule.
- `documenter` wording: "Write the landing date as the date"; fix-record merge sections written as bold bullets; the feature "Sections" list is not marked feature-only; stray blank lines.
- `landing-records.md`: § *Verify* flags an introduced ADR that is no longer Proposed; the state-doc check uses `#<n>` as a proxy; the `#<n>` source on a rerun; the refresh-trigger wording; `gh pr diff` size limits; Strict-mode slips.
- `/feature-merge`: `:116` says it is the "only producer of a summary"; `:425` "picks up from Gate 1" for closeout halts; the `:350` example contradicts `landing-records.md`; the case-3 previous-PR choice; pull-failure advice when the branch is gone; force-delete in P2b.
- `/fix`: the fix-record-exists check runs after branch creation; a ledger source has no title for the slug or the PR title; the fix-record shape is restated; a stop at the lane's limit loses a § *Confirm* answer; a paste with no state.
- `engineer`: no fix-lane form for "Files (new)", Red's test paths, the `## Completed steps` entry, or the `step N:` commit subject.
- `/checkpoint`: a fix-lane park neither clears nor records `Summary:`.
- `/record-merge`: a slug from a custom-convention branch can miss the backfill rules; deferred `CLAUDE.md` records are not shown in the proposal; no guard against an open records PR; a declined delta is proposed again; an introduced ADR that is no longer Proposed.
- `CLAUDE.md`: the test-entry separator; `documenter` never names the `**PR:**` link line; a long README sentence; a misplaced inventory paragraph.

The scoped re-review of the final fix wave found these. Each one can wait past 0.15.0.

- `/pr-review` `:130`: the halt line does not include the `Active feature` condition.
- `/build` `:28`: the hand-authored setup does not name `Active branch`.
- `/pr-review` `:63`: an instruction is inside the `**Writes:**` line.
- `/fix` `:136` restates the § 6a reset, which `/feature-start` § *Phase G* already owns.
- `/pr-review` `:92` and `:115`: the sentences are too long for Strict mode.
- `/feature-merge` `:397`: the local-merge closeout clear does not list `## Completed steps` or `## Open questions`. This existed before 0.15.0.
- The no-origin fallback covers a repo with no `origin`. It does not cover a local merge in a repo that has an `origin`.
