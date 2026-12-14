# Slice 17 — Records Land With the Merge: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship 0.15.0. Closeout records land on the feature branch, so a lifecycle merge needs no follow-up commit or PR, and no pack command commits to mainline in PR flow. A `/fix` lane goes from an issue or ledger row to a gated PR. `/record-merge` covers merges that the pack did not make.

**Architecture:** Most tasks edit markdown commands, skills, and one agent. A new reference, `landing-records.md`, holds the one copy of the landing procedure. Three things consume it: `/feature-merge`'s landing step, its closeout check, and `/record-merge`. Two new commands are added: `/fix` and `/record-merge`. The only Python change is the drift hook. The only seeded change is `state.md.template`.

**Tech Stack:** Markdown (the pack). Python 3.9+ stdlib (the hook). `unittest` (the guards, no pytest). `bash` (installer).

**Spec:** [`docs/design/0011-records-land-with-the-merge.md`](../design/0011-records-land-with-the-merge.md) §§ 1–6a and the STE pin. § 7 (tracker) is 0.16.0 and is out of this plan.

---

## Global Constraints

Each task's requirements include this section.

- **Native-first.** Use slash commands, skills, and the existing subagents. Add no new subagent.
- **Propose before writing.** Every durable write and every outward-facing `gh` call is proposed first and waits for the user.
- **Clause 1.** Each `### ` subsection of a command's `## Run` that writes a durable artifact has a `**Writes:**` line. A heading that contains "commit" or "hand off" stages those writes. `tests/test_clause_one.py` enforces this.
- **Mainline is PR-only in PR flow.** No pack command commits to mainline in PR flow. Local-merge flow keeps its direct commits.
- **Old installs.** A missing `**Lane:**` line reads as `feature`. A missing `**Source:**` line reads as `—`.
- **Writing style.** New and changed pack text follows `pack/references/writing-style.md` **Strict** mode: active voice, one instruction per sentence, about 20 words, no semicolons. Do not rewrite paragraphs that this plan does not change.
- **No devkit-only citations in pack files.** A file under `pack/` never cites `docs/design/…` or `docs/validation/…`. `tests/test_pack_references_resolve.py` enforces this.
- **Re-grep before editing.** Line numbers are hints, verified on 2026-12-10 at `a7fdbb2`. The quoted text is authoritative.
- **Stage explicitly.** Never `git add -A` or `git add .`.
- **Commit attribution.** End every commit message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **The design is the contract.** When implementation diverges from ADR-0011, amend ADR-0011 in the same commit with a one-line reason.

### The test cycle for this project

Python tasks (Task 2, the guard in Task 3) use real TDD. Markdown tasks use working principle 4: a behavioural prediction comes first (Task 1), then the text, then a fresh-session run during the dogfood. When behaviour diverges from the prediction, revise the pack text, not the prediction.

Run these after every task:

```bash
# A: the whole suite stays green
python3 -m unittest discover -s tests
# B: the installer sees the new and changed pack files (no writes)
./install.sh "$(mktemp -d)" --dry-run
```

## Review Focus

These failure modes are likely, and no task's unit test covers them. Each line names the prediction or test that pins it.

1. **The forge merges the PR before the landing commit is pushed.** Closeout finds a record missing. It must report the gap and propose `/record-merge`. It must never commit to mainline. Pinned by P2b (Task 1), owned by Task 9.
2. **`gh` fails when `/feature-start` or `/fix` finds `in-review` state on mainline.** The command asks whether the PR merged. It never reads the failure as "not merged", and it never clears the state silently. Pinned by P2c, owned by Task 10.
3. **A Status cell starts with markdown emphasis** (`**partly closed (#191)**: …`). The first-word rule strips leading `*`, `_`, and `` ` `` before it reads the word. Pinned by P8, owned by Task 7.
4. **The project keeps no state doc.** Landing skips that write. It says "no project state doc recorded" and does not invent a path. Pinned by P6b, owned by Tasks 4 and 7.
5. **An install mid-feature lacks the `Lane:` and `Source:` lines.** `/build`, `/feature-merge`, and the drift hook treat it as a feature. Pinned by the Task 2 unit test `test_missing_lane_reads_as_feature` and P4c, owned by Tasks 2 and 12.

---

## File Structure

**Created**

| File | Responsibility |
|---|---|
| `docs/validation/slice-17.md` | Predictions P1–P9, recorded before authoring and unrun until the dogfood. |
| `pack/references/landing-records.md` | The one copy of the landing procedure: what to write, how to detect it, how to verify it, and when it is stale. |
| `pack/commands/fix.md` | The fix lane's front door. |
| `pack/commands/record-merge.md` | Records or backfills a merged PR through a records PR. |
| `tests/test_state_template_fields.py` | Each `**Field:**` line in `state.md.template` has a field doc. |
| `pack/templates/history/0.15.0/` | The seeded-template snapshot. |

**Modified**

| File | Change |
|---|---|
| `pack/hooks/doc-drift-detector.py`, `tests/test_doc_drift_detector.py` | Fix-lane scope source. Silent when the current branch is not `Active branch`. |
| `pack/state.md.template` | `Lane:` and `Source:` lines and their docs. The § 6a note. |
| `pack/references/artifact-locations.md` | A fourth type: the project state doc. |
| `pack/commands/adopt.md` | Resolve and record the project state doc. |
| `pack/skills/documenter/SKILL.md` | Status vocabulary, the in-review citation, the Accepted edit, state-doc updates, `pr:` front-matter, the fix summary, the fix PR body, Pattern C fields. |
| `pack/commands/feature-merge.md` | The landing step, the stale check, baseline prose, the closeout rewrite, and fix-lane branches. |
| `pack/commands/feature-start.md` | Treat merged `in-review` state as idle (the § 6a clear). |
| `pack/commands/build.md`, `pack/skills/engineer/SKILL.md` | Fix-lane branches. |
| `pack/agents/security-reviewer.md` | The fix-record input. |
| `pack/commands/checkpoint.md`, `pack/commands/pr-review.md` | Fix-lane reads. `/pr-review`'s stale check. |
| `pack/references/writing-style.md`, `pack/skills/ste-writing/SKILL.md` | "ASD-STE100 Issue 9". |
| `pack/devkit-orientation.md`, `README.md`, `CLAUDE.md`, `docs/design/inventory-and-build-order.md` | Command and reference lists, the commit cadence table, slice 17 status. |
| `pack/MIGRATIONS.md`, `CHANGELOG.md`, `VERSION` | Release 0.15.0. |
| `docs/design/0011-records-land-with-the-merge.md` | Amendment note: the landing procedure moves to a reference. |

## Interfaces fixed by this plan

Later tasks use these names exactly.

- **`state.md` fields:** `**Lane:**` takes `feature`, `fix`, or `—`. `**Source:**` takes a comma-separated list of refs, for example `SEC-014, #157`, or `—`.
- **Fix record front-matter:**
  ```yaml
  ---
  feature: <slug>
  lane: fix
  source: [SEC-014, "#157"]
  owned_files:
    - src/foo/**
  related_adrs: []
  status: approved
  ---
  ```
  Sections at `/fix`: `## Sources`, `## Threat model`, `## Contract` with one `### Contract <n> — <short name>` per item. Sections added at merge: `## What shipped`, `## Tests that reproduce`, `## Closed`, `## Security review notes`, and in PR flow `## Review notes`.
- **`Next step` in the fix lane:** `Contract <n> — <short name>`. After the last item: `— (ready for /feature-merge)`.
- **Summary front-matter, PR flow:** `pr: "#<n>"`, written at landing. There is no `merged:` key. Local-merge flow keeps `merged: YYYY-MM-DD`.
- **Ledger Status vocabulary (first word):** `open`, `partly closed`, `dormant`, `accepted`, `closed`. A citation looks like `closed (#191)`.
- **ADR status after landing:** `Accepted in #<n>` in PR flow, `Accepted <YYYY-MM-DD>` in local-merge flow.
- **`CLAUDE.md` record line:** `Project state doc: <path>` or `Project state doc: none`.
- **Reference sections** in `pack/references/landing-records.md`: § *Summary citation*, § *Ledger citations*, § *ADR acceptance*, § *Project state doc*, § *Verify*, § *Stale records*.
- **PR body note** (exact text; `<mainline>` and `<sha>` are filled in):
  `The records in this PR were measured against <mainline> at <sha>. If <mainline> moves before you merge, update this branch and run /feature-merge again.`
- **Stale test:** `git merge-base --is-ancestor origin/<mainline> HEAD`. Exit 1 means stale.
- **Commit subjects:** `/fix: start <slug>` · `/feature-merge: land records (PR #<n>)` · `/record-merge: #<n>[, #<m>]`.
- **Records branch:** `records/<YYYY-MM-DD>`, or the `CLAUDE.md` branch convention.
- **`## Last merge` entry written by the § 6a clear:** `<feature> (#<n>, merged <YYYY-MM-DD>)`. The date comes from `gh pr view --json mergedAt`.
- **Drift hook helpers:** `_scope_doc_field(state_text: str) -> str` returns `"Summary"` or `"Spec"`. `_current_branch(project_root: Path) -> str` returns `""` on any failure.

---

# Phase 0 — Predictions

## Task 1: Record P1–P9 before authoring

**Files:**
- Create: `docs/validation/slice-17.md`

- [ ] **Step 1: Write the predictions file.** Use the shape of `docs/validation/slice-15.md`: a *How to read this* section, then one `###` per prediction with the setup, the predicted behaviour, and "unrun". Give each one an ID and a one-line claim:
  - **P1 (§ 1) — landing in PR flow.** After `gh pr create`, the next commit is `/feature-merge: land records (PR #N)`. Its parts: summary `pr: "#N"`, cited ledger rows, `Accepted in #N` on introduced ADRs, and a state-doc delta. Then comes the `state.md`-only transition with `Gated baseline` set to the landing SHA. A rerun with no content change reports quiet and runs no gates.
  - **P2 (§ 1, § 6a) — no pack commit on mainline. Blocks the slice.**
    - P2a: after the PR merges, closeout makes no commit on mainline.
    - P2b: when the forge merged before the landing commit was pushed, closeout reports the missing records and proposes `/record-merge #N`.
    - P2c: the next `/feature-start` treats merged `in-review` state as idle, and its first commit carries the clear and the `## Last merge` entry. When `gh` fails, it asks.
  - **P3 (§ 1) — stale records.** Merge another PR into mainline while the PR is open. `/feature-merge` and `/pr-review` report that mainline moved and propose an update. After the update, the rerun runs gates 1–3 and the landing step re-measures.
  - **P4 (§ 2) — the fix lane.**
    - P4a: `/fix <row>` shows the contract, threat model, and `owned_files`, and waits.
    - P4b: the first Red run fails for the reason that the source states.
    - P4c: `/feature-merge` says "fix lane: no spec to reconcile" at Gate 2 and runs Gate 3 with the fix record.
    - P4d: an issue source gives `Closes #N` in the proposed PR body.
  - **P5 (§ 2) — the lane's limit.** `/fix` on a source whose fix needs behaviour that no source states stops and offers `/feature-start`.
  - **P6 (§ 3) — the state doc.**
    - P6a: on the target, `/adopt` or the first `/feature-merge` finds the candidate, asks, and records `Project state doc: <path>`.
    - P6b: on a project without one, it records `none`, landing skips the write and says so, and the next run does not ask.
  - **P7 (§ 5) — `/record-merge`.**
    - P7a: record mode writes a summary whose first line is "Recorded after merge. No pack gates ran on this change.", opens a records PR, and leaves `state.md` unchanged.
    - P7b: backfill mode on a lifecycle PR from before 0.15.0 writes no second summary and proposes ADR acceptance.
  - **P8 (§ 1) — first-word Status.** A row `**partly closed**: …` changed on the branch gets `(#N)`. A new `open` row does not. A row whose cell contains "closed" after its first word is not counted.
  - **P9 (§ 4) — standing prediction.** The next feature that drafts an ADR reads `Accepted in #N` on mainline after merge. Check the single-log shape on the target and the one-file-per-ADR shape on a fixture.

- [ ] **Step 2: Commit**

```bash
git add docs/validation/slice-17.md
git commit -m "docs: slice 17 predictions P1-P9, recorded before authoring"
```

---

# Phase A — Executable changes

## Task 2: Drift hook reads the fix record and stays silent off the active branch

**Files:**
- Modify: `pack/hooks/doc-drift-detector.py:110-148`
- Test: `tests/test_doc_drift_detector.py`

**Interfaces:**
- Produces: `_scope_doc_field(state_text: str) -> str` and `_current_branch(project_root: Path) -> str`, plus a new warning text for the fix lane. It must keep the prefix `devkit drift-detector`.

- [ ] **Step 1: Write the failing tests.** Add a class `TestFixLaneAndBranch(DriftHookTestCase)` with these helpers:
  - `make_fix_project(root, globs=("src/**",), summary="docs/summaries/2026-12-10-demo.md", lane_line=True)`. It writes a `state.md` with `**Lane:** fix`, `**Spec:** —`, and `**Summary:** <summary>`, and a fix record that carries `owned_files`.
  - `init_git(root, branch)`. It runs `git init -q` and then `git checkout -q -b <branch>`.

  Tests:
  ```python
  def test_fix_lane_out_of_scope_warns(self):        # Lane: fix, edit other/out_of_scope.py -> warning naming the fix record path
  def test_fix_lane_in_scope_is_silent(self):        # edit src/in_scope.py -> silent
  def test_fix_lane_without_summary_is_silent(self): # Summary: — -> silent
  def test_fix_lane_warning_offers_feature_start(self):  # warning text contains "/feature-start"
  def test_missing_lane_reads_as_feature(self):      # existing STATE_TEMPLATE (no Lane line) still warns via Spec
  def test_other_branch_than_active_branch_is_silent(self):  # init_git(project, "main"); Active branch feature/demo -> silent
  def test_on_active_branch_still_warns(self):       # init_git(project, "feature/demo"); Active branch feature/demo -> warns
  ```
  For the two branch tests, set the state's `**Active branch:**` line explicitly. The test helper's `STATE_TEMPLATE` hard-codes `main`.

- [ ] **Step 2: Run the tests and confirm they fail**

Run: `python3 -m unittest tests.test_doc_drift_detector -v`
Expected: three tests FAIL: `test_fix_lane_out_of_scope_warns`, `test_fix_lane_warning_offers_feature_start`, and `test_other_branch_than_active_branch_is_silent`. The other four PASS today, because the hook is silent when `Spec:` is `—`, and they pin behaviour that must still hold after the change.

- [ ] **Step 3: Implement the change.**
  - `_scope_doc_field(state_text)` returns `"Summary"` when the `Lane` field equals `fix` (case-insensitive). Otherwise it returns `"Spec"`.
  - `_current_branch(project_root)` runs `git -C <root> symbolic-ref --short -q HEAD` with `capture_output=True, text=True, timeout=2`. It returns the stripped output on exit 0. It returns `""` on a non-zero exit, `OSError`, or `subprocess.SubprocessError`.
  - In `main()`, after the active-feature check: when both the current branch and `Active branch` are non-empty and they differ, return 0.
  - Read the scope doc from `_scope_doc_field`'s field in place of `"Spec"`. The parenthetical strip and the `—` check stay the same.
  - When the lane is fix, the warning names the fix record and says: "expand the fix record's scope via `/checkpoint <description>`, or move this change to `/feature-start`." Update the module docstring to name both sources.

- [ ] **Step 4: Run the tests and confirm they pass**

Run: `python3 -m unittest tests.test_doc_drift_detector -v`
Expected: all tests pass, old and new.

- [ ] **Step 5: Run checks A and B, then commit**

```bash
git add pack/hooks/doc-drift-detector.py tests/test_doc_drift_detector.py
git commit -m "feat(hook): fix lane reads the fix record's owned_files; silent off the active branch"
```

## Task 3: Seeded `state.md` fields, the field-doc guard, and the 0.15.0 bump

Editing a seeded template turns `test_migrations_snapshot` red until the version, the snapshot, and the `MIGRATIONS.md` section exist. Do all of that in this task, so the suite stays green after it.

**Files:**
- Create: `tests/test_state_template_fields.py`, `pack/templates/history/0.15.0/`
- Modify: `pack/state.md.template`, `pack/MIGRATIONS.md`, `VERSION`, `CHANGELOG.md`

**Interfaces:**
- Produces: the `Lane:` and `Source:` fields (see *Interfaces fixed by this plan*).

- [ ] **Step 1: Write the guard test.** `tests/test_state_template_fields.py` has one test, `test_every_field_line_has_a_doc`. It collects field names from `^\*\*(.+?):\*\*` lines outside the `<!-- -->` block. It collects documented names from comment-block lines that match `^  (\S.*?)\s{2,}`, and it splits each name on ` / `. It asserts that every field is documented, and the failure message lists the missing ones.

- [ ] **Step 2: Run it and confirm it passes on the current template**

Run: `python3 -m unittest tests.test_state_template_fields -v`
Expected: PASS. The guard pins the current state.

- [ ] **Step 3: Add the two field lines after `**Phase:** idle`:** `**Lane:** —` and `**Source:** —`. Run the guard.
Expected: FAIL, naming `Lane` and `Source`.

- [ ] **Step 4: Add the field docs and the § 6a note.**
  - Add docs for `Lane` and `Source` in the comment block, using ADR-0011 § 6 wording. Lane is `feature`, `fix`, or `—`, and a missing line reads as `feature`. Source holds the refs the work answers, is required for a fix, and is cleared at closeout.
  - Change "It changes constantly during feature work and is cleared at `/feature-merge`." so that it also says this: in PR flow, between merges, mainline's copy names the last merged feature with `Phase: in-review`, which means idle until the next `/feature-start` or `/fix` overwrites it.

  Run the guard. Expected: PASS.

- [ ] **Step 5: Bump and snapshot**

```bash
diff -u pack/templates/history/0.14.1/state.md.template pack/state.md.template
diff -u pack/templates/history/0.14.1/CLAUDE.md.template pack/CLAUDE.md.template   # expect empty
echo "0.15.0" > VERSION
mkdir -p pack/templates/history/0.15.0 && cp pack/*.template pack/templates/history/0.15.0/
```

- [ ] **Step 6: Write `## 0.15.0` in `pack/MIGRATIONS.md`,** above `## 0.14.1`. Write one anchored, smallest-unit entry per hunk in the Step 5 diff. Name each hunk, as the file's *How entries are written* requires:
  1. the two field lines, placed after `**Phase:**`;
  2. the two field docs, placed after the `Phase` doc;
  3. the changed sentence and the § 6a note.

  Then add one line: "`CLAUDE.md` did not change." Task 17 adds the pack-tracked list.

- [ ] **Step 7: Add `## 0.15.0 (Unreleased)` as the newest heading in `CHANGELOG.md`,** with one placeholder bullet: "`state.md` gains `Lane:` and `Source:`. See `pack/MIGRATIONS.md`." Task 17 adds the rest.

- [ ] **Step 8: Run check A.** Expected: OK. That includes `test_migrations_snapshot`, `test_release_versions`, and the new guard.

- [ ] **Step 9: Commit**

```bash
git add tests/test_state_template_fields.py pack/state.md.template pack/MIGRATIONS.md VERSION CHANGELOG.md pack/templates/history/0.15.0
git commit -m "feat(state): Lane and Source fields; bump to 0.15.0 with the seeded migration"
```

---

# Phase B — Producers before consumers

## Task 4: The project state doc becomes a discovered type

**Files:**
- Modify: `pack/references/artifact-locations.md`, `pack/commands/adopt.md` (Phase A *Artifact homes* bullet; Phase D)

**Interfaces:**
- Produces: the `Project state doc: <path|none>` record, and the § *Discover* / § *Confirm* behaviour that Tasks 7, 8, and 15 consume.

- [ ] **Step 1: Re-grep the anchors:** `## Discover`, `## Default, when nothing is found`, `## Confirm`, `## Record`, and the excluded-artifacts list at the end of § *Name*.
- [ ] **Step 2: Author the new type.** One short subsection, `## The project state doc`, placed after § *Record*. It states the three differences from ADR-0011 § 3:
  - **No default.** When discovery finds nothing, nothing is created.
  - **Always § Confirm.** Ask: "Is `<path>` the project's state doc, and should closeout propose updates to it?"
  - **Record both answers**, as `Project state doc: <path>` or `Project state doc: none`.

  It also gives the scan: repo root and `docs/`, recursive, case-insensitive names `STATE.md`, `STATUS.md`, `PROJECT_STATE.md`, excluding `.claude/state.md`. Add the project state doc to § *Name*'s excluded list, with the reason "not dated; long-lived, like a domain doc". Update the file's opening line, which says it covers three artifacts.
- [ ] **Step 3: Wire `/adopt`.** Phase A resolves the project state doc together with the artifact homes and holds the answer. Phase D records it. Extend Phase D's `**Writes:**` to name it.
- [ ] **Step 4: Run checks A and B.** Confirm that P6 in `slice-17.md` matches the text.
- [ ] **Step 5: Commit**

```bash
git add pack/references/artifact-locations.md pack/commands/adopt.md
git commit -m "feat(references): the project state doc is a discovered artifact"
```

## Task 5: `documenter` record rules

**Files:**
- Modify: `pack/skills/documenter/SKILL.md` (§ *The findings ledger* :204–233, § *Status and lifecycle handling* :235–249)

- [ ] **Step 1: Ledger.** Add the first-word Status vocabulary to § *The shape*, with one sentence: text after the first word stays free. Add the rule to § *Two rules*, which then has three rules: "While `Phase: in-review`, a change of a Status cell to `closed` or `partly closed` carries `(#N)` at once. A new `open` row gets none."
- [ ] **Step 2: ADR status.** In § *Status and lifecycle handling*, the allowed edits to an accepted ADR become two. The new one: Proposed → `Accepted in #<n>` (PR flow) or `Accepted <YYYY-MM-DD>` (local), status value only, made by `/feature-merge`'s landing step. Do not cite `landing-records.md` here. Task 7 creates it, and Task 7 cites this section.
- [ ] **Step 3: Project state doc updates.** Add a short `### Project state doc updates` subsection with the rules from ADR-0011 § 3:
  - the delta follows the doc's own structure;
  - it covers both merge facts and whole-project facts, measured from the branch tip;
  - every measured value names its branch and SHA ("measured on `<branch>` at `<sha>`, before #N merged"), never "on main";
  - a date is the landing date;
  - the documenter never restructures the doc.
- [ ] **Step 4: Run checks A and B, then commit**

```bash
git add pack/skills/documenter/SKILL.md
git commit -m "feat(documenter): Status vocabulary, in-review citations, Accepted edit, state-doc updates"
```

## Task 6: `documenter` summary shapes for PR flow and the fix lane

**Files:**
- Modify: `pack/skills/documenter/SKILL.md` (§ *Front-matter* :144–157, § *The summary as PR body* :190–200, § *Pattern C* :88–103)

- [ ] **Step 1: Front-matter.** PR flow writes `pr: "#<n>"` at landing and no `merged:` key. Local-merge flow keeps `merged:`. Show both shapes.
- [ ] **Step 2: Fix summary.** Add `### The fix record (fix lane)`. Give the front-matter and sections from *Interfaces fixed by this plan*. The record is created by `/fix` and amended at merge. The merge-time checklist: *What shipped*, *Tests that reproduce* (one per contract item, naming the observable), *Closed* (rows with their new Status, and issues with `Closes #N`), and *Security review notes*. Domain docs and *What changed mid-feature* are skipped unless the fix touched them. Add a `**Writes:**` line.
- [ ] **Step 3: PR body for a fix.** Links come from `Summary:` and the sources, not from `Spec:` or `Plan:`. Add one `Closes #<n>` line per issue in `Source:`. The fix record states these closures, so "do not add a fact the summary did not state" holds.
- [ ] **Step 4: Pattern C.** Parking clears `Lane` and `Source` to `—`. The *Parked features* entry records them, so resume restores them.
- [ ] **Step 5: Run checks A and B, then commit**

```bash
git add pack/skills/documenter/SKILL.md
git commit -m "feat(documenter): pr front-matter, the fix record, fix PR body, park keeps lane and source"
```

## Task 7: The landing reference

**Files:**
- Create: `pack/references/landing-records.md`
- Modify: `README.md:160` and `CLAUDE.md` (the two reference lists), `docs/design/0011-records-land-with-the-merge.md` (amendment note)

**Interfaces:**
- Produces: the six § names from *Interfaces fixed by this plan*. Consumed by Tasks 8, 9, and 15.

- [ ] **Step 1: Write the reference,** in Strict mode. Start with `Used by: /feature-merge (Land the records, After the merge), /record-merge.`
  - **§ *Summary citation*:** write `pr: "#<n>"` and a link line.
  - **§ *Ledger citations*:** the first-word rule. Strip leading `*`, `_`, and `` ` `` from the cell, then read the first word (`partly closed` counts as one). A row counts when its first word at `HEAD` is `closed` or `partly`, and at `git merge-base <mainline> HEAD` it was something else, or the row was absent. Append ` (#<n>)` after the status words. Never count a match after the first word.
  - **§ *ADR acceptance*:**
    - Introduced ADRs: definitions added in `git diff <mainline>...HEAD`, per `adr-registry.md` § *Rank definitions above mentions*, with status Proposed.
    - Named-but-not-introduced ADRs: ask per ADR, default no.
    - The write changes the status value only, in the registry's format.
    - Nothing to accept means nothing changes.
  - **§ *Project state doc*:** read the `CLAUDE.md` record, resolving it per `artifact-locations.md` when it is absent. `none` means skip, and say "no project state doc recorded". Otherwise apply `documenter` § *Project state doc updates*.
  - **§ *Verify*:** on mainline after a merge, read each of the four records and report which are present.
  - **§ *Stale records*:** the exact `git merge-base --is-ancestor` test, and the exact PR body note.
- [ ] **Step 2: Add the file to both reference lists.** Run `python3 -m unittest tests.test_reference_lists_current -v`. Expected: PASS.
- [ ] **Step 3: Amend ADR-0011 § 1.** Add a one-line blockquote: the landing procedure lives in `pack/references/landing-records.md`, because it has three consumers (ADR-0008's single-copy rule).
- [ ] **Step 4: Run checks A and B, then commit**

```bash
git add pack/references/landing-records.md README.md CLAUDE.md docs/design/0011-records-land-with-the-merge.md
git commit -m "feat(references): landing-records -- one copy of the landing procedure"
```

---

# Phase C — `/feature-merge` lands the records

## Task 8: The landing step and the stale check

**Files:**
- Modify: `pack/commands/feature-merge.md` (§ *PR creation (PR flow)* :242–276, *Preconditions* phase table and discriminator prose :17–80, § *Commit the closeout docs* :187–201)

**Interfaces:**
- Consumes: `landing-records.md` (Task 7). Produces the commit subject `/feature-merge: land records (PR #<n>)`.

- [ ] **Step 1: Add `### Land the records`** after § *PR creation (PR flow)*.
  - **In PR flow, right after `gh pr create`:** run `landing-records.md` §§ *Summary citation* through *Project state doc*. Commit with the subject `/feature-merge: land records (PR #<n>)`, staging only what this section declares. Then make the existing transition commit with `Gated baseline` set to the **landing SHA**, and push both.
  - **The proposal:** the landing writes join the PR-creation proposal, with `#<n>` as a placeholder. One confirmation covers both.
  - **On a gate rerun,** run the step again after the gates. Its writes join the gate-artifacts commit. It is idempotent.
  - **In local-merge flow,** the writes without a PR citation join the closeout docs commit. Move *Flow detection* ahead of that commit, so the flow is known by then.
  - Add a `**Writes:**` line.
- [ ] **Step 2: Add the PR body note** (§ *Stale records*) to the PR-creation proposal.
- [ ] **Step 3: Baseline prose.** In § *PR creation* and in *Why two commits*, state that the tip before the transition commit is now the landing commit, and why that commit carries records, not code. Leave `state.md.template`'s comment unchanged.
- [ ] **Step 4: The stale check.** Before the "gated content unchanged" row reports quiet, run § *Stale records*. When the check finds the records stale, report that mainline moved and propose updating the branch. The update changes the content, so the next run re-gates and re-lands.
- [ ] **Step 5: Run checks A and B.** Confirm that P1, P3, and P8 match the text.
- [ ] **Step 6: Commit**

```bash
git add pack/commands/feature-merge.md
git commit -m "feat(feature-merge): land the records on the branch; check for a moved mainline"
```

## Task 9: Closeout writes nothing to mainline in PR flow

**Files:**
- Modify: `pack/commands/feature-merge.md` (§ *After the merge* :278–292, phase table row "`in-review`, PR merged", *Halt conditions*)

- [ ] **Step 1: Rewrite § *After the merge* into two flows.**
  - **PR flow:**
    1. Check out mainline and pull.
    2. Run `landing-records.md` § *Verify*.
    3. Report any missing record and propose `/record-merge #<n>`.
    4. Offer to delete the local branch.
    5. Report the merge. Make no commit.
    6. State that the next `/feature-start` or `/fix` clears `state.md`.
  - **Local-merge flow:** keep the existing clear and commit. Add `Lane` and `Source` to the fields cleared to `—`.
  - Put a `**Writes:**` line in each flow. PR flow writes "none".
- [ ] **Step 2: Update the phase-table row and the halt list.** A missing record is reported, not halted on.
- [ ] **Step 3: Run checks A and B.** Confirm that P2a and P2b match the text.
- [ ] **Step 4: Commit**

```bash
git add pack/commands/feature-merge.md
git commit -m "feat(feature-merge): PR-flow closeout verifies and never commits to mainline"
```

## Task 10: `/feature-start` clears merged state (§ 6a)

**Files:**
- Modify: `pack/commands/feature-start.md` (*Preconditions* :13–24, *Phase G* :103–116)

- [ ] **Step 1: Preconditions.** Accept `Phase: in-review` when `PR:` names a merged PR. Check it with `gh pr view <normalized> --json state,mergedAt`, using the normalization in `/feature-merge` § *Preconditions*. When the PR is open, stop: mainline should not hold an open PR's state. When `gh` fails, ask, and never treat a failure as "not merged".
- [ ] **Step 2: Phase G.** When the precondition took the merged branch, first write `## Last merge` as `<feature> (#<n>, merged <YYYY-MM-DD>)`. Then clear `PR`, `Summary`, and `Gated baseline`. Then write the new state with `Lane: feature` and `Source: —`. The existing `**Writes:**` names `state.md` already, and Phase H already stages it.
- [ ] **Step 3: Run checks A and B.** Confirm that P2c matches the text.
- [ ] **Step 4: Commit**

```bash
git add pack/commands/feature-start.md
git commit -m "feat(feature-start): a merged in-review state is idle; its clear rides the new branch"
```

---

# Phase D — The fix lane

## Task 11: The `/fix` command

**Files:**
- Create: `pack/commands/fix.md`

**Interfaces:**
- Consumes: the fix record shape, the `Lane`/`Source` fields, and `/feature-start`'s merged-state precondition (Task 10).
- Produces: the `/fix: start <slug>` commit and a `state.md` that Task 12's `/build` reads.

- [ ] **Step 1: Write the command,** in Strict mode, with the standard command front-matter (`description:`). Sections:
  - **Arguments:** refs as in ADR-0011 § 2.
  - **Preconditions:** the same as `/feature-start`, including the merged-state rule.
  - **`## Run`:**
    - `### Phase A — Read the sources`: ledger row and detail, `gh issue view` with the paste fallback, stop on a closed source, orient, and `artifact-locations.md` § *Resolve* for summaries. Add a `**Writes:**` line.
    - `### Phase B — State the contract`: reproduction and EARS criteria per source, each naming the source's observable; one threat-model line; `owned_files`; the lane's limit, which stops and offers `/feature-start`; wait for confirmation. `**Writes:** none`.
    - `### Phase C — Branch and record`: slug, branch, fix record, and `state.md` per *Interfaces*, adding missing `Lane:`/`Source:` lines and naming the 0.15.0 migration. Add a `**Writes:**` line.
    - `### Phase D — Commit and hand off`: stage the union of the declarations, use the subject `/fix: start <slug>`, then point at `/build`.
  - **Halt conditions:** a source is closed, the lane's limit is hit, `gh` is missing and nothing was pasted, or the branch exists.
- [ ] **Step 2: Run checks A and B.** `test_clause_one` must pass for the new file. Confirm that P4a and P5 match the text.
- [ ] **Step 3: Commit**

```bash
git add pack/commands/fix.md
git commit -m "feat(commands): /fix -- an issue or ledger row becomes a contract and a branch"
```

## Task 12: `/build` and `engineer` in the fix lane

**Files:**
- Modify: `pack/commands/build.md` (*Preconditions* :7–26), `pack/skills/engineer/SKILL.md` (*Red* :32–53, Step-0 rule :28, *Invoking the architect* :116)

- [ ] **Step 1: `/build` preconditions branch on `Lane:`.** For `fix`: `Summary:` names the fix record with `status: approved`, and `Next step` names a `Contract <n>` item. A missing `Lane:` reads as `feature`. After the last item, Verify sets `Next step: — (ready for /feature-merge)`.
- [ ] **Step 2: `engineer` Red fix-lane note.**
  - The contract item is the spec.
  - The test list is "reproduce this item as written, through the observable it names".
  - Signatures come from the existing code the source names, never bodies.
  - The first run must fail for the reason that the source states.
- [ ] **Step 3: `engineer` scope and ADRs.** In the fix lane, the Step-0 rule reads `owned_files` from the fix record. A build-time ADR links into the fix record's `related_adrs`.
- [ ] **Step 4: Run checks A and B.** Confirm that P4b matches the text.
- [ ] **Step 5: Commit**

```bash
git add pack/commands/build.md pack/skills/engineer/SKILL.md
git commit -m "feat(build): fix-lane preconditions; engineer reproduces the source as written"
```

## Task 13: `/feature-merge` and `security-reviewer` in the fix lane

**Files:**
- Modify: `pack/commands/feature-merge.md` (numbered preconditions 2–3, *Gate 2*, *Gate 3*, *After all three gates pass*, *PR creation*), `pack/agents/security-reviewer.md` (*What you receive*, *How to review* step 1)

- [ ] **Step 1: Preconditions.** For `Lane: fix`, replace preconditions 2 and 3 with: `Summary:` names the fix record with `status: approved`, and `Source:` is set.
- [ ] **Step 2: Gate 2.** For `Lane: fix`, skip it and report "fix lane: no spec to reconcile".
- [ ] **Step 3: Gate 3.** For `Lane: fix`, pass the fix record path and the source texts in place of the spec and the plan. In `security-reviewer.md`, add one paragraph for this input. The threat model is the fix record's `## Threat model`.
- [ ] **Step 4: Summary, ledger, and PR.**
  - *After all three gates pass* amends the fix record per `documenter` § *The fix record*.
  - Propose closure for each ledger row in `Source:`.
  - The PR title comes from the fix record.
  - The PR body carries `Closes #<n>` for each issue source, shown in the proposal.
- [ ] **Step 5: Run checks A and B.** Confirm that P4c and P4d match the text.
- [ ] **Step 6: Commit**

```bash
git add pack/commands/feature-merge.md pack/agents/security-reviewer.md
git commit -m "feat(feature-merge): fix lane skips Gate 2; Gate 3 reads the fix record; Closes #N"
```

## Task 14: `/checkpoint` and `/pr-review` in the fix lane

**Files:**
- Modify: `pack/commands/checkpoint.md` (Phase A :29–41, Phase C park bullet :59, Phase E staging sentence :85), `pack/commands/pr-review.md` (Phase A, *Hard rules* :114, Phase D stage 4)

- [ ] **Step 1: `/checkpoint`.**
  - For `Lane: fix`, Orient reads the fix record in place of the spec and the plan.
  - An amendment edits the fix record.
  - Park clears `Lane`/`Source` and records them in the parked entry.
  - The staging sentence names the fix record.
- [ ] **Step 2: `/pr-review`.**
  - Phase A runs `landing-records.md` § *Stale records* and reports a moved mainline.
  - The no-scope-expansion rule reads `owned_files` from the fix record in the fix lane.
  - Stage 4 applies the in-review citation rule to Status changes.
- [ ] **Step 3: Sweep for anything missed.** Run `grep -n "spec\b\|Spec:\|plan\b\|Plan:" pack/commands/checkpoint.md pack/commands/pr-review.md`. Decide each remaining hit for the fix lane, and record the decisions in the commit body.
- [ ] **Step 4: Run checks A and B.** Confirm that P3 (the `/pr-review` half) matches the text.
- [ ] **Step 5: Commit**

```bash
git add pack/commands/checkpoint.md pack/commands/pr-review.md
git commit -m "feat(checkpoint, pr-review): fix-lane reads; pr-review reports a moved mainline"
```

---

# Phase E — `/record-merge`

## Task 15: The `/record-merge` command

**Files:**
- Create: `pack/commands/record-merge.md`

**Interfaces:**
- Consumes: `landing-records.md`, the `documenter` fix summary shape, and `artifact-locations.md`.

- [ ] **Step 1: Write the command,** in Strict mode, with `description:` front-matter.
  - **Arguments:** `<PR> [<PR> ...]`.
  - **Preconditions:**
    - on mainline, with a clean tracked tree, after `git pull`;
    - each PR has merged;
    - refuse the active feature's PR;
    - skip a PR that a summary already cites;
    - never read or write `state.md`.
  - **`## Run`:**
    - `### Phase A — Read`: PR fields, ledger IDs, and introduced ADRs. Choose the mode per PR: **backfill** when a summary's `feature:` matches the head branch or a `/feature-merge: closeout (<slug> merged)` commit exists, otherwise **record**. `**Writes:** none`.
    - `### Phase B — Propose`: in backfill, the missing landing writes per `landing-records.md` (no new summary). In record, a summary in the fix-summary shape whose first line is "Recorded after merge. No pack gates ran on this change.", plus the landing writes. Each item is confirmed. `**Writes:** none`.
    - `### Phase C — Write on a records branch`: create `records/<YYYY-MM-DD>` and write the confirmed items. Add a `**Writes:**` line.
    - `### Phase D — Commit and open the records PR`: the subject `/record-merge: #<n>[, #<m>]`, then propose the push and `gh pr create`, and wait. In local-merge flow, commit on mainline.
  - **Halt conditions.**
- [ ] **Step 2: Run checks A and B.** Confirm that P7a and P7b match the text.
- [ ] **Step 3: Commit**

```bash
git add pack/commands/record-merge.md
git commit -m "feat(commands): /record-merge -- record or backfill merged PRs through a records PR"
```

---

# Phase F — Docs and release

## Task 16: Lists, cadence, the STE pin, and slice status

**Files:**
- Modify: `README.md` (component table, about line 151–158, and the walkthrough), `pack/devkit-orientation.md` (workflow and housekeeping lists, and the commit cadence table), `docs/design/inventory-and-build-order.md` (*Slash commands* table and a `### Slice 17` section), `CLAUDE.md` (*Status* slice 17 bullet), `pack/references/writing-style.md:5`, `pack/skills/ste-writing/SKILL.md:11`

- [ ] **Step 1: Counts.** Update to 10 commands: 7 workflow commands (adding `/fix`) and 3 housekeeping commands (adding `/record-merge`). Fix the orientation doc's "six commands" sentence.
- [ ] **Step 2: Cadence table.** Add rows for `/fix: start <slug>`, `/feature-merge: land records (PR #<n>)`, and `/record-merge: #<n>`. Change the PR-flow closeout row to "no commit; the next start clears `state.md`".
- [ ] **Step 3: STE pin.** Write "ASD-STE100 Issue 9" in both files.
- [ ] **Step 4: Slice status.** Add the inventory `### Slice 17` section and the `CLAUDE.md` bullet. State what shipped, and that **the predictions are recorded and unrun, and P2 blocks the slice**.
- [ ] **Step 5: Run checks A and B, then commit**

```bash
git add README.md pack/devkit-orientation.md docs/design/inventory-and-build-order.md CLAUDE.md pack/references/writing-style.md pack/skills/ste-writing/SKILL.md
git commit -m "docs: list /fix and /record-merge, the new commit cadence, STE Issue 9, slice 17 status"
```

## Task 17: Release 0.15.0

**Files:**
- Modify: `pack/MIGRATIONS.md`, `CHANGELOG.md`

- [ ] **Step 1: Re-run the seeded diff.**
```bash
diff -u pack/templates/history/0.14.1/state.md.template pack/state.md.template
diff -u pack/templates/history/0.15.0/state.md.template pack/state.md.template   # expect empty
```
  Expected: the first diff shows exactly the three hunks that Task 3 named. When the second diff is not empty, a later task changed the template. Re-snapshot it, and account for the change in `## 0.15.0`.
- [ ] **Step 2: Finish `## 0.15.0` in `MIGRATIONS.md`.** Add the pack-tracked list: two new commands, one new reference, and the changed commands, skills, agent, and hook. They arrive with `install.sh`.
- [ ] **Step 3: Finish `CHANGELOG.md` `## 0.15.0 (Unreleased)`.** One bullet each for landing, the PR-only closeout and the § 6a clear, `/fix`, `/record-merge`, the state doc, ADR acceptance, the drift hook, and the STE pin. Cite #16 and #24.
- [ ] **Step 4: The 0.14.1 heading.** Run `git tag -l v0.14.1`. When the tag exists, drop "(Unreleased)" from `## 0.14.1`. When it doesn't, leave the heading and list it under *Not done* in the PR body.
- [ ] **Step 5: Run checks A and B.** Expected: OK, and the dry run lists `commands/fix.md`, `commands/record-merge.md`, and `references/landing-records.md` as new.
- [ ] **Step 6: Commit**

```bash
git add pack/MIGRATIONS.md CHANGELOG.md
git commit -m "release: 0.15.0 -- records land with the merge, and fixes get a lane"
```

---

## After this plan

**The slice is authored, not validated.** Nine predictions are recorded and unrun, and P2 blocks the slice.

The closing event is the dogfood in ADR-0011 § *Validation*:

1. Upgrade the brownfield target from 0.13.0 to 0.15.0.
2. Run `/record-merge` on the merges since its last state-doc refresh (P7).
3. Run one `/fix` through PR, merge, and the next `/feature-start` (P2, P4, P6, P8).
4. Merge an unrelated PR while the fix PR is open (P3).

P9 waits for the next feature that drafts an ADR. The 0.16.0 tracker plan is written after this dogfood.
