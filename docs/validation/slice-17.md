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
