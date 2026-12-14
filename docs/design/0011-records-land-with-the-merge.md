# ADR-0011: Records Land With the Merge, and Fixes Get a Lane

**Status:** Accepted — built in 0.15.0, unvalidated
**Date:** 2026-12-10
**Deciders:** [user], Claude (design partner)
**Issues:** [#16](https://github.com/balorette/devkit-flow/issues/16), [#24](https://github.com/balorette/devkit-flow/issues/24) (0.15.0) · [#15](https://github.com/balorette/devkit-flow/issues/15) phase 1 (0.16.0)
**Slice:** 17
**Extends:** [ADR-0003](0003-pr-lifecycle-and-findings-triage.md) (PR lifecycle), [ADR-0008](0008-step-invariants.md) (`Gated baseline`, carriers), [ADR-0009](0009-declared-writes-and-verified-authority.md) (`**Writes:**` declarations, discovered locations). Cited, not amended.

---

## Context

### A merge leaves the records behind

`/feature-merge` writes the summary and the findings rows **before** the PR exists. They cannot cite the PR. Closeout (`feature-merge.md` § *After the merge*) makes one write: it clears `.claude/state.md`. Three records are left out:

- **PR citations.** The summary and the ledger rows the feature closed do not name the PR.
- **The project's own state doc.** Many projects keep a durable "where things stand" file beside the pack's artifacts. The pack does not know it exists.
- **ADR status.** `architect.md:75` drafts every ADR as `**Status:** Proposed`. Nothing in the pack ever changes that value.

Evidence from the brownfield target (issue #16, issue #24):

- `main` carries 9 separate PRs whose only job is to refresh the project state doc after a merge.
- One feature merge cost three follow-up writes: a commit that cites the PR in the summary and ledger, the closeout commit, and a later state-doc PR.
- Eight ADRs drafted during features, ADR-013 to ADR-020, still read Proposed. *Method:* the status line under each `## ADR-` heading of the target's decisions log, 2026-12-10. Issue #24 counted ADR-013 to ADR-018 when it was filed. ADR-019 and ADR-020 came later.

The refresh PRs change more than the line for the merge. Three of them (#187, #192, #290 on the target) also rewrote sprint position, the next-artifact rows, the open-finding counts, and the mypy and pytest baselines. A landing step that writes only the merge's own row would leave those refresh PRs in place.

### Mainline is PR-only

The owner's rule (2026-12-10): **in PR flow, the only way to reach mainline is a PR.** Today's closeout breaks this rule. It commits the `state.md` clear directly on mainline (`/feature-merge: closeout`, `04d9e87` on the target). So the rule changes closeout as well as the new commands.

### Merges outside the lifecycle are fixes

Of 12 merges in the #16 sample, 7 skipped `/feature-merge`. All 7 were the owner's own `fix/` PRs. Each closed ledger rows or issues (for example SEC-014, #157, TEST-005). They added between 123 and 1,577 lines.

The owner's reason: **the fixes felt too small for a full spec and plan.** Size was not the reason. The *what* and the *why* already existed in an issue or a ledger row. A spec would restate them.

The pack disagrees with the owner today. `spec-and-plan-depth.md` § *When minimum-viable is correct* allows the light path for three shapes only: a one-line change, a refactor inside one module, and doc-only work. A bug fix that crosses layers defaults to typical depth. Most of the 7 fixes would need a typical spec and plan.

This gap also blocks #15. The #15 findings rule says that the fixing PR says `Closes #N` and marks the ledger row closed in the same diff. That rule works only when fix PRs go through the pack.

## Goals

1. A lifecycle merge needs **no follow-up commit or PR** to correct its records. In PR flow, the pack never commits to mainline, and that includes the `.claude/state.md` clear.
2. A fix that answers an existing issue or ledger row has a lane that is lighter than a feature. The lane keeps **test-first**, the **security gate**, and **a written record** of the fix.
3. An ADR that a merge accepts reads `Accepted` on mainline when the merge lands.
4. A merge that the pack had no part in can still be recorded, by one housekeeping command.
5. (0.16.0) The project's GitHub tracker moves with the work.

## Non-goals

- Trackers other than GitHub. Projects-only operations with no fallback. Epics and sub-issues.
- Engineer code quality (#13), triage receipts (#25), acceptance mapping (#26). These move to 0.17.0.
- A pack-created project state doc. The pack updates one only when the project already keeps one.

## Anti-goals

These outcomes are failures even when the code works:

- The pack writes a record or touches the tracker without a proposal that the user confirms.
- The fix lane skips the failing test first, or skips Gate 3.
- The fix lane becomes a way to ship **new behaviour** without a spec.
- A record asserts a fact that is not yet true on mainline, or that nothing verified.
- `/record-merge` reads as if the pack reviewed code that no gate saw.

## Constraints

- **Native-first.** Use slash commands, skills, and the existing subagents. Add no new subagent.
- **Propose before writing.** Every durable write and every outward-facing `gh` call is proposed first.
- **Clause 1 (ADR-0008, ADR-0009).** Each new phase that writes declares it with a `**Writes:**` line. A carrier commit stages what the producers declare. `tests/test_clause_one.py` enforces this for commands.
- **Seeded files.** A change to `state.md.template` ships only with a `pack/MIGRATIONS.md` entry that names each hunk, and a template snapshot. Follow the release cycle in the authoring `CLAUDE.md`.
- **Mainline is PR-only in PR flow.** No pack command commits to mainline in PR flow. Local-merge flow is unchanged: there, a direct commit on mainline is the flow itself.
- **Readers tolerate old installs.** An install that has not applied the 0.15.0 migration lacks the new `state.md` fields. Every reader treats a missing `Lane:` as `feature` and a missing `Source:` as `—`.
- **Writing style.** New and changed pack text follows `pack/references/writing-style.md`: Strict mode for agent instructions. Do not rewrite existing paragraphs that this ADR does not change.

## Approaches considered

### Choice 1: when the closeout records land

| | Approach | Trade-off | Verdict |
|---|---|---|---|
| A | After the merge, on mainline. | Every fact is true when it is written. Mainline is PR-only, so each merge needs its own closeout PR, which is the follow-up #16 removes. | Rejected |
| B | On the feature branch, right after the PR opens. | Content on a feature branch describes mainline **after** the merge. The writes become true when they land. A PR that closes unmerged never lands them. Costs: state-doc conflicts between open PRs, a change to `Gated baseline`, and an Accepted ADR to amend if review reverses it. | **Chosen** |
| C | Predict the PR number before `gh pr create`. | The #16 comment forbids inventing the number. A race with any other PR makes it wrong. | Rejected |

### Choice 2: the shape of the fix lane

| | Approach | Trade-off | Verdict |
|---|---|---|---|
| A | A mode of `/feature-start`, `/build`, and `/feature-merge`. | One lifecycle. Fix-specific branching goes into three long files. `feature-merge.md` already has 316 lines. | Rejected |
| B | A new `/fix` command for the start. `/build` and `/feature-merge` are shared and read a `Lane:` field. | The front door is separate and short. The merge, the gates, and the closeout stay as one copy, so fixes and features keep their records the same way. `/build` and `/feature-merge` each gain a small branch on `Lane:`. | **Chosen** |
| C | A fully separate fix command, from start to merge. | It copies the gates and the closeout. The two copies drift. | Rejected |

The owner chose B for both choices and a two-release split.

## Decision

### 1. The landing step: records land on the branch

Add a section to `feature-merge.md`: **Land the records**. It writes the facts that become true when the PR merges.

> **Amendment (2026-12-10) — the landing procedure lives in a reference.** `pack/references/landing-records.md` holds the one copy of this procedure, because three places run it: *Land the records*, closeout's check, and `/record-merge` ([ADR-0008](0008-step-invariants.md) clause 3's corollary). After the merge it reads the change set from `gh pr diff <n>`, because `git merge-base <mainline> HEAD` on mainline no longer isolates the PR. Before the merge it bases the change set on `origin/<mainline>` after `git fetch origin <mainline>`, because a stale local `<mainline>` pulls other PRs' closures into the change set, and the landing step would then cite this PR for closures it did not make: a record that asserts a fact that is not true.

> **Amendment (2026-12-14) — `gh` gets the PR's repo.** Each `gh pr` call in the landing procedure takes the caller's normalized ref, `<ref>`, and not the bare number. `state.md`'s `PR:` field and `/record-merge` both accept `owner/repo#N` and URLs. A bare number selects a PR in the checkout's own repo, so the summary could link an unrelated PR, and § *Verify* could read the wrong diff (PR #30 review).

**What it writes:**

1. The PR reference in the summary at the `Summary:` path: a `pr: "#N"` front-matter field and a link line. In PR flow the summary does not get a `merged:` date at authoring, because the merge date is not known then. The PR records it. Local-merge flow keeps `merged:` as today.
2. The PR reference in the Status cell of each ledger row that this branch closed or partly closed. Example cell: `closed (#191)`.

**How to tell that this branch closed a row.** Read the **first word** of the Status cell, never a word match anywhere in the cell. A row counts when its first word at `HEAD` is `closed` or `partly`, and its first word at the merge base was something else. A row that is new on this branch and starts `open` gets no citation in Status. The target's free-text Status cells are the reason for this rule: a match on "closed" anywhere in the cell read three open rows as fixed (issue #15, comment of 2026-11-18).

> **Amendment (2026-12-14) — a further partial closure counts.** Under the rule above, a second fix to a `partly closed` row landed no citation. Now, when a row's first word is `partly` on both sides and its Status cell changed, landing asks whether this PR closed another part. The default answer is no, because the change can be a note only. § *Verify* does not check such rows, so a declined citation is not proposed again (PR #30 review).

0.15.0 therefore ships the fixed first-word vocabulary from the #15 comment: `open`, `partly closed`, `dormant`, `accepted`, `closed`. Add it to `documenter` § *The findings ledger*. Text after the first word stays free. 0.16.0 keeps the issue filing.
3. ADR status changes, per § 4.
4. A delta to the project state doc, per § 3, when the project keeps one.

**PR flow, at PR creation.** The order becomes:

1. Closeout docs commit (exists today).
2. Push and `gh pr create`. This returns `#N` (exists today).
3. **Landing commit.** Write the four items above. Subject: `/feature-merge: land records (PR #N)`. Stage only the files that the landing step declares.
4. Transition commit (exists today). It stages `.claude/state.md` only. It sets `Gated baseline` to the **landing commit's** SHA.
5. Push both commits.

**One confirmation.** The PR-creation proposal already waits for the user. Add the landing writes to that same proposal, with `#<n>` as a placeholder. One confirmation covers both.

**`Gated baseline` keeps its rule.** The rule says the baseline is the tip before the `state.md`-only transition commit. That tip is now the landing commit. The landing commit carries records, not code. This is the same reasoning that already puts the gate artifacts commit inside the baseline on a rerun. Amend the prose in `feature-merge.md` to say so. The comment in `state.md.template` stays true as written, so it does not change.

**On a gate rerun.** The landing step runs again after the gates. It is idempotent: it writes only what is missing, such as a row closed during review. Its writes join the gate artifacts commit. The rest of the rerun recipe does not change: two commits, then the baseline moves. A quiet rerun runs no gates and no landing step.

**While the PR is open, writers cite the PR.** When `Phase` is `in-review`, any pack command that changes a Status cell to `closed` or `partly closed` puts `(#N)` in it at once. A new `open` row gets no citation in Status. Add this rule to `documenter` § *The findings ledger*. Most later citations then need no landing pass.

**Local-merge flow.** There is no PR number. The landing writes, without citations, join the closeout docs commit before the merge proposal.

**When main moves before the merge.** The landing step writes whole-project facts from the branch tip: counts, baselines, sprint position (§ 3). Those facts go stale when another PR merges into mainline first. The test needs no stored value: the records are stale when `git merge-base --is-ancestor origin/<mainline> HEAD` fails.

- **The PR body carries a note.** Add one line to the PR body: "The records in this PR were measured against `<mainline>` at `<sha>`. If `<mainline>` moves before you merge, update this branch and run `/feature-merge` again." The person who clicks Merge sees it.
- **The pack checks it on every `in-review` pass.** `/feature-merge` checks it before it reports a quiet rerun. `/pr-review` checks it in Phase A. When the test fails, report that mainline moved and propose updating the branch.
- **The refresh is a normal rerun.** Updating the branch changes its content. The content check then reruns gates 1–3, and the landing step runs again after them. Code that arrived from mainline gets gated too.

> **Amendment (2026-12-10) — the note's SHA moves with the records.** `<sha>` is `git merge-base origin/<mainline> HEAD`, and the rerun after a branch update proposes a `gh pr edit` that replaces the note line, so the note never names a point the records no longer describe.

**After the merge (closeout), PR flow.** Closeout writes nothing to mainline.

1. Check out mainline and `git pull`.
2. Read the summary, the ledger rows, the ADRs, and the project state doc. Confirm that the landing writes arrived. They can be missing when the PR merged before the landing commit was pushed, or when the user declined a landing write.
3. When an item is missing, do not commit it. Report it, and propose `/record-merge #N`, which carries it in a records PR (§ 5).
4. Offer to delete the local feature branch. Report the merge.

The `state.md` clear moves to the start of the next lane (§ 6a).

**After the merge (closeout), local-merge flow.** No change: closeout commits the `state.md` clear on mainline, as today.

### 2. The fix lane

#### `/fix <ref> [<ref> ...]` — new command, `pack/commands/fix.md`

A ref is a ledger ID (`SEC-014`), an issue number (`#157`), `owner/repo#N`, or an issue URL. One fix can answer several refs.

**Preconditions:** the same as `/feature-start`. `Active feature` is `none`. `Phase` is `idle`. The tree is clean. The current branch is mainline.

**Phase A — Read the sources.**

- For a ledger ID, read the row and its detail section at the ledger's discovered path.
- For an issue, run `gh issue view <ref> --json title,body,state,labels,milestone`. When `gh` is missing or not authenticated, ask the user to paste the issue text, and say why.
- When a source is already closed, stop and report it.
- Orient: read `CLAUDE.md` conventions and the domain doc for the code that the sources name. Run `artifact-locations.md` § *Resolve* for summaries.

**Phase B — State the contract.** For each source, write:

- the defect as it shows today (the reproduction), and
- the expected behaviour as EARS acceptance criteria. Each criterion names the observable that the source names: the command, the endpoint, or the entry point.

Add one line of threat model. Take it from the domain doc or the source. The user confirms it with the contract. Gate 3 reads it in place of a spec.

**The lane's limit.** The fix lane restores or tightens behaviour that a source already states. When the work needs behaviour that no source states, stop. Offer `/feature-start`, and pass the sources as brainstorm input. The architect can still be invoked during a fix, by the `engineer` skill's normal rule. An ADR from a fix is allowed.

Show the contract. **Wait for the user to confirm it.** That confirmation is the approval.

**Phase C — Branch and record.**

1. Propose a slug from the first source's title. Confirm it.
2. Create the branch. Use the `CLAUDE.md` branch convention. The default is `fix/<slug>`.
3. Write the **fix record** at `<summaries dir>/YYYY-MM-DD-<slug>.md`. Front-matter: `feature: <slug>` (the key matches the summary front-matter), `lane: fix`, `source: [<refs>]`, `owned_files: [<paths>]`, `related_adrs: []`, `status: approved`. Sections: *Sources* (with links), *Threat model*, *Contract* (one numbered item per criterion, with its reproduction). The merge-time sections come later. `owned_files` lists the files that the sources name and the files that the reproduction touches. The user confirms it with the contract.
4. Write `.claude/state.md`: `Active feature: <slug>`, `Active branch`, `Lane: fix`, `Source: <refs>`, `Phase: building`, `Spec: —`, `Plan: —`, `Summary: <fix record path>`, `Next step: Contract 1 — <short name>`. When the `Lane:` or `Source:` line is missing, add it, and name the 0.15.0 migration.
5. Commit the fix record and `state.md`. Subject: `/fix: start <slug>`. Declare both writes.

Stop. Point the user at `/build`.

**The fix record is the summary, written early.** A fix has one durable doc for its whole life. It holds the contract from the start. At merge it gains the *What shipped* section. `/feature-merge` already amends a summary that `Summary:` names, so it does not author a second one. A fix makes one durable doc where a feature makes three, so working principle 6 is not at risk.

#### Scope drift in the fix lane

`pack/hooks/doc-drift-detector.py` returns early when `Spec:` is `—`, and that is what `/fix` writes. Without a change, a fix has no scope guard, and anti-goal 3 rests on the Phase B stop rule alone.

Change the hook: when `Lane: fix`, read `owned_files` from the fix record at the `Summary:` path. Every other behaviour stays the same. This is a Python change. Write its cases in `tests/test_doc_drift_detector.py` first. The `engineer` Step-0 rule and the `/pr-review` no-scope-expansion rule read `owned_files` from the spec today. For a fix, they read it from the fix record.

#### `/build` with `Lane: fix`

Branch the preconditions on `Lane:`. For `fix`, replace the three plan checks with these:

- `Summary:` names the fix record, and its front-matter says `status: approved`.
- `Next step` names a contract item in the fix record.

The run does not change. The `engineer` skill runs one red → green → refactor → verify → commit cycle per contract item. After the last item, `Next step` becomes `— (ready for /feature-merge)`.

#### `engineer` with `Lane: fix`

Add a short fix-lane note to **Red**:

- **The tester's inputs.** The contract item is the spec. The test list is "tests that reproduce this item as written, through the observable it names." The type signatures are those of the existing code that the source names. Pass signatures only. Never pass bodies.
- **The first failing run must fail for the reason that the source states.** A test that fails for another reason does not reproduce the defect.
- **Build-time ADRs** link into the fix record's `related_adrs`, not into a spec or a plan.

#### `/feature-merge` with `Lane: fix`

- **Preconditions 2 and 3** become: `Summary:` names the fix record with `status: approved`, and `Source:` is set.
- **Gate 1** does not change.
- **Gate 2** is skipped. Say so in the run report: "fix lane: no spec to reconcile". The reproducing test from Red does the job of the acceptance coverage check.
- **Gate 3** runs. The caller passes the fix record and the source texts in place of the spec and the plan. `security-reviewer.md` § *What you receive* gains one paragraph for this input. The threat model is the line in the fix record.
- **Summary authoring** amends the fix record: *What shipped*, the reproducing tests, the rows and issues closed, and the security review notes. `documenter` gains a short fix variant of the summary checklist.
- **Ledger rows** named in `Source:` get a proposed closure in the closeout docs commit. The landing step adds `(#N)`.
- **PR creation, landing, rerun, and closeout** are the same as for a feature. The PR title comes from the fix record's title.
- **`Closes #N` for issue sources.** When a source is an issue, the fix record names it under the issues the fix closes, and the PR body says `Closes #N`. The PR-creation proposal shows that line, so the user confirms it. This is the only tracker write in 0.15.0. Without it, an issue-sourced fix merges while its issue stays open, and the fix record claims a closure that did not happen.

> **Amendment (2026-12-14) — Gate 2 checks the contract.** With Gate 2 skipped, nothing checked that `/build` ran every contract item. The fix-lane preconditions accepted an approved record, Gate 1 passed because the missing tests were never written, and Gate 3 checks security. The fix lane now runs one Gate 2 check: each `### Contract <n>` item has a `## Completed steps` entry that names its reproducing test, and that test exists. The preconditions also stop when `Next step` still names a contract item. The `engineer` skill writes the entry as `- Contract <n> — <short name>. … Test: <name>.` (PR #30 review).

### 3. The project state doc is a discovered artifact

Add a fourth artifact type to `artifact-locations.md`: **project state doc**. It differs from specs, plans, and summaries in three ways:

1. **No default.** When discovery finds nothing, the pack creates nothing.
2. **Always confirm.** The pack never wrote this file. A candidate always goes to § *Confirm*, with this question: "Is `<path>` the project's state doc, and should closeout propose updates to it?"
3. **Record both answers.** Record the path, or record `none`. A recorded `none` stops the next command from asking again.

**Discover:** read the `CLAUDE.md` record first. Otherwise, scan the repo root and `docs/` for files named like `STATE.md`, `STATUS.md`, or `PROJECT_STATE.md`, case-insensitive. Exclude `.claude/state.md`.

**Who resolves it:** `/adopt` Phase A resolves it with the other artifact homes and records it in Phase D. `/feature-merge` and `/record-merge` resolve it at their first need when no record exists.

**The update covers the whole doc, from the branch tip.** The owner chose this (2026-12-10) over a merge-facts-only update, because a separate refresh gets forgotten and the doc goes stale. The documenter proposes a delta in the doc's own structure:

- facts about this merge: the shipped row, the deploy steps and live gaps it adds, the "in review" line, and a "last updated" line;
- facts about the whole project: sprint position, the next-artifact rows, finding counts, and verification baselines.

**Every measured value names where it was measured.** Write the branch and the SHA, for example "measured on `fix/<slug>` at `<sha>`, before #N merged". Never write "measured on main" for a value taken on a branch. A count says how it was counted, as the target's doc already does. A date is the landing date. It is not a merge date.

The documenter never restructures the doc. The file is not dated and is not named in `state.md`. It is long-lived, like a domain doc.

When main moves before the merge, these facts go stale. § 1 *When main moves before the merge* covers the check and the refresh.

### 4. ADR acceptance

**Which ADRs:**

1. **Introduced by this branch.** An ADR whose definition appears as added lines in `git diff <mainline>...HEAD` and whose status is Proposed. A definition is a heading or a filename, as `adr-registry.md` § *Rank definitions above mentions* defines it. The landing step proposes Accepted for each one.
2. **Named but not introduced.** A Proposed ADR in `related_adrs` that this branch did not add. Ask per ADR whether this merge accepts it. The default answer is no.

**The write:** change the status value only, in the registry's existing format. In PR flow, write `Accepted in #N`. There is no date, because the merge date is not known at landing and git records it. In local-merge flow, write `Accepted <YYYY-MM-DD>`.

**Both registry shapes** work the same way: one file per ADR, and one log with a heading per ADR.

**No ADR accepted:** nothing changes.

**`documenter` § *Status and lifecycle handling*** allows one edit to an accepted ADR today: the change to `Superseded by`. Add the second: Proposed → Accepted, at landing, on the status value only.

> **Amendment (2026-12-14) — a reversal writes a rejected value.** Review can reverse an ADR that this branch introduced. Its Status then takes the registry's rejected value, or `Rejected in #N` when the registry has none. It never goes back to `Proposed`. A `Proposed` value made the next landing pass and `/record-merge` propose acceptance again, and § *Verify* reported the ADR as missing after the merge. Acceptance proposes only for `Proposed`. § *Verify* reports an introduced ADR with a rejected value as none expected. When later review restores the decision, the Status goes back to `Accepted in #N` (PR #30 review).

### 5. `/record-merge` for merges outside the lifecycle

New housekeeping command, `pack/commands/record-merge.md`: `/record-merge <PR> [<PR> ...]`.

**Preconditions:** on mainline, the tracked tree is clean, and `git pull` is done. Each PR has merged (`gh pr view --json state,mergedAt`). It refuses a PR whose head branch is the active feature, because that PR closes out through `/feature-merge`. It skips a PR that a summary already cites. It does not read or write `.claude/state.md`, so it runs in any phase.

> **Amendment (2026-12-10) — no active-branch refusal, and a verify-based skip.** `/record-merge` refuses no PR by `Active branch` and never reads `.claude/state.md`, because every input PR has already merged and PR-flow closeout writes nothing to mainline: on mainline that field names the last merged lane, which is the PR that closeout's § *Verify* sends here. It skips a PR only when `landing-records.md` § *Verify* reports every record present, and otherwise proposes exactly the missing ones, because a summary that already cites the PR can still lack a landing write that the user declined, or the acceptance of an ADR that a hand-cited older summary never answered. A summary also selects backfill when it holds the PR's canonical citation, `pr: "#N"` or the `**PR:** [#N](<url>)` link line that § *Verify* checks. Any other link to the PR only makes it a candidate that the user confirms, because a summary that links an ungated PR as prior art would otherwise drop the no-gates line for that PR.

**Two modes, chosen per PR:**

- **Backfill**: a PR that went through `/feature-merge` before 0.15.0. Its summary exists but cannot cite the PR. Detect it by a summary whose `feature:` slug matches the PR's head branch, or by a `/feature-merge: closeout (<slug> merged)` commit on mainline after the merge. Do **not** write a second summary, and do **not** write the "no gates ran" line. The gates ran. Propose the landing writes that the PR missed: the citation in the existing summary, the ledger citations, ADR acceptance, and the state-doc delta. This mode is how the target's eight Proposed ADRs get an answer.
- **Record**: every other merged PR. Run Phases A to C below.

> **Amendment (2026-12-10) — backfill states nothing about gates, and a link is only a candidate.** The backfill bullet above says "The gates ran." `/record-merge` does not assert that. Nothing in it checks which gates saw the code that merged, so backfill writes citations only. It neither adds nor removes the "no gates ran" line. Detection has four rules, in order: the canonical citation, a `feature:` slug that matches the head branch, a summary that links the PR in another form, and a closeout commit for the slug. The third rule only offers a candidate. The user confirms it, or the PR falls through to the fourth rule. A link alone never selects backfill.

**Phase A — Read.** Read the PR title, body, merge date, changed files, and `closingIssuesReferences`. Find ledger IDs in the title and body. Find ADRs that the PR's diff introduced.

**Phase B — Propose.** Propose a short summary in the fix-summary shape, from the PR body and the diff. Check each claim per `documenter`'s claim check. Propose closure for each ledger row that the PR names, with `(#N)`. Propose ADR status changes per § 4, and a project state doc delta per § 3. The user confirms each item.

**The summary says that no gates ran.** Its first line says: "Recorded after merge. No pack gates ran on this change." The pack never implies that it reviewed code it did not see.

**Phase C — Write, commit, and open a records PR.** Mainline is PR-only, so `/record-merge` never commits there.

1. Create a branch from mainline: `records/<YYYY-MM-DD>`, or the `CLAUDE.md` branch convention.
2. Write the confirmed items. Declare every write.
3. Commit. Subject: `/record-merge: #N` (or `#N, #M` for several PRs).
4. Propose the push and `gh pr create`. Wait for the user's confirmation.

One records PR can carry several merged PRs. Batch them when you can: the backlog on the target is several merges long. In local-merge flow, commit on mainline instead.

### 6. Seeded-file change: two `state.md` fields

`pack/state.md.template` gains two lines after `**Phase:**`:

```
**Lane:** —
**Source:** —
```

The field docs in the template's comment block gain:

- **Lane:** `feature` or `fix`. `—` when idle. A missing line reads as `feature`.
- **Source:** the issue and ledger refs that the work answers. Required for a fix. Optional for a feature. In 0.16.0 it carries the tracker issue. `—` when idle. Cleared at closeout.

`/checkpoint park` keeps both fields in the parked entry. `CLAUDE.md.template` does not change in 0.15.0.

The comment block also gains a note for § 6a. In PR flow, between merges, mainline's `state.md` names the last merged feature with `Phase: in-review`. The next `/feature-start` or `/fix` clears it. Until then it means idle. The sentence "It changes constantly during feature work and is cleared at `/feature-merge`" changes to match.

`pack/MIGRATIONS.md` § 0.15.0 names three hunks: the two field lines, the two field docs, and the § 6a note with its changed sentence. Each one gets an anchored, smallest-unit entry.

> **Amendment (2026-12-10) — the field docs name both flows, and the migration has four hunks.** The `Source` doc does not say "Cleared at closeout", because PR-flow closeout writes nothing to mainline (§ 1). It says that in PR flow the next `/feature-start` or `/fix` clears the field, and in local-merge flow `/feature-merge` clears it. Review found the same false claim in the `Summary` doc, the `PR` doc, and the Open-questions paragraph about `Phase: in-review`. All three gained the same two-flow wording. So `pack/MIGRATIONS.md` § 0.15.0 names four hunks: the two field lines, the two field docs, the § 6a note with its changed sentence, and the three reworded "cleared at" statements.

### 6a. The `state.md` clear moves to the next start

In PR flow, mainline's `.claude/state.md` arrives with the feature's merge. It still reads `Phase: in-review` and names the merged PR. Closeout no longer clears it (§ 1).

**The next lane clears it.** `/feature-start` and `/fix` read mainline's `state.md` in their preconditions. When `Phase` is `in-review` and the PR in `PR:` has merged, they treat it as idle:

- **`/feature-start` and `/fix`** overwrite it with the new lane's state, on the new branch. Before that, they move the merged feature to `## Last merge`. Their first commit carries the clear, and it reaches mainline in their own PR.
- **`/record-merge` does not touch it.** A records PR that edits `state.md` would conflict with any lane branch in flight, because that branch edits the same file.
- **When `PR:` names a PR that has not merged**, stop and report. Mainline should not hold an open PR's state.
- **When `gh` fails**, ask whether the PR merged. Never treat a failed call as "not merged". This is the existing rule.

> **Amendment (2026-12-10) — the clear covers a merged lane in any phase, and resets the whole idle shape.** `/feature-start` § *Preconditions* treats the state as idle when the lane's PR has merged, whatever its `Phase`. The forge can merge the PR before the landing and transition commits are pushed. Then mainline's `state.md` shows a phase other than `in-review` and `PR: —`. So the check reads `PR:` when it is set. When `PR:` is `—`, it runs `gh pr list --head <Active branch> --state merged`. It makes no `gh` call when `Active feature` is `none`. On the merged path, `/feature-start` and `/fix` reset `state.md` to the idle pointer shape before they write the new lane. They write the `## Last merge` entry, clear `PR`, `Summary`, `Gated baseline`, and `Source`, remove `## Completed steps`, set `## Open questions` back to `- (none)`, and keep `## Parked features`. Without the reset, each new lane inherited the merged lane's step list and open questions. Gate 2 cross-checks `## Completed steps`, so it could count steps that the new lane never ran.

**What a reader on mainline sees.** Between merges, mainline's `state.md` names the last merged feature with `Phase: in-review`. The template's comment says that this means idle. A reader on mainline must not act on that feature.

**Effect on other readers.** `/build`, `/checkpoint`, and `/pr-review` already check that the current branch matches `Active branch`. On mainline, that check fails, so they stop. The drift hook must stay silent on mainline in this state. The builder checks this (*Left to the builder*).

> **Amendment (2026-12-10) — this slice adds the branch check.** The paragraph above states the check as already present. It was not. `/checkpoint` checked only that `Active feature` is not `none`. `/pr-review` passed on mainline, because mainline's `state.md` reads `Phase: in-review` with `PR:` set, so it could propose `review:` commits and a push of mainline. `/build` had no branch check either. This slice adds one to all three: when `Active feature` is not `none`, the current branch must match `Active branch`. On mainline, each command stops and points at `/feature-start` or `/fix`. `/checkpoint` keeps its no-active-feature exception for a `CLAUDE.md` or orientation amendment.

### 7. Tracker phase 1 (0.16.0): direction

This ADR fixes the direction. The 0.16.0 plan is written after the 0.15.0 dogfood (working principle 2). The #15 comment of 2026-12-02 is the base, with these changes:

- `Source:` from § 6 carries the issue. There is no separate `Issue:` field. Spec front-matter gains `source:` for features.
- A new reference, `tracker.md`, holds every `gh` operation and the repo-only fallback in one copy. Each touchpoint cites it. `/adopt` discovers the tracker setting and records it in `CLAUDE.md` conventions.
- `/feature-start #N` and `/fix #N` read the issue.
- The PR body says `Closes #N` for each issue in `Source:`. The PR takes the issue's milestone. The Project item moves to In Review.
- Closeout confirms that the issue closed and that the Project item is Done.
- Findings: the issue is filed when the row is written. The ledger gains an **Issue** column. The first-word Status vocabulary already ships in 0.15.0 (§ 1), so 0.16.0 can open and close issues from it mechanically. The fix lane is where most finding issues close.
- Open at plan time: whether the issue body copies the row's detail or links to it (the drift trade-off in the #15 comment of 2026-11-18), and the `project` token scope.

## Consequences

- **No pack commit on mainline in PR flow.** A lifecycle merge brings every record with it. The `state.md` clear rides in the next lane's PR. A missed landing write goes through a records PR.
- **Mainline's `state.md` lags between merges.** It names the last merged feature until the next lane starts. The template comment says so.
- **Whole-project facts can go stale before the merge.** The PR body note and the `in-review` check say when. The refresh is a branch update and a rerun.
- **Two open PRs can conflict on the project state doc.** This is a normal merge conflict in a docs file. The landing commit is small. Accept it.
- **An Accepted ADR in an open PR can be reversed by review.** Then `/pr-review` or `/checkpoint` amends its status to a rejected value. The text on the branch stays true at the moment of merge.
- **Lifecycle commands gain a `Lane:` branch.** `/build` and `/feature-merge` branch in their preconditions. `/feature-merge` also branches at Gate 2 and Gate 3. `/checkpoint` and `/pr-review` read spec and plan paths in places. The builder must find each such place and decide what it does for a fix.
- **The drift hook changes.** `doc-drift-detector.py` gains a fix-lane branch and new test cases. This is the only Python change in 0.15.0.
- **The commands list grows from 8 to 10.** Update README, `devkit-orientation.md`, and `docs/design/inventory-and-build-order.md`. `install_lib.py`'s `TRACKED_DIRS` already covers `commands/`.
- **The STE standard gets its first real use.** The new pack text is written in Strict mode.
- **Pin the standard's issue.** `writing-style.md:5` and `ste-writing/SKILL.md:11` cite ASD-STE100 with no issue number. Add "Issue 9" to both. This is a pack-tracked change and needs no migration.

## Validation

Record the behavioural predictions in `docs/validation/slice-17.md` before the dogfood. Then dogfood on the brownfield target:

1. Upgrade the target from 0.13.0 to 0.15.0 with `docs/upgrade-0.13-to-0.14.md` and the 0.14.0 and 0.15.0 sections of `MIGRATIONS.md`.
2. Run `/record-merge` on the merges since the target's last state-doc refresh.
3. Run `/fix` on one open ledger row or issue, through PR, merge, and closeout.
4. **Pass condition:** after the merge, mainline gains no pack commit and no follow-up PR. The summary and the closed ledger rows cite the PR. The project state doc update, whole-project sections included, arrived in the merge itself. The next `/feature-start` or `/fix` clears `state.md` in its own PR.
5. **Staleness prediction:** merge another PR into the target's mainline while the fix PR is open. `/feature-merge` reports that mainline moved and proposes the update. After the update, the rerun gates the merged code and the landing step re-measures.
6. **Standing prediction:** the next feature that drafts an ADR reads `Accepted in #N` on mainline after merge, with no extra commit. Check the single-log shape on the target. Check the one-file-per-ADR shape on a fixture.

The executable guards that apply: `test_clause_one.py` (new phases declare writes), `test_migrations_snapshot.py` (the 0.15.0 entry), and `test_release_versions.py`.

## Release plan

- **0.15.0:** §§ 1–6, and the STE issue pin. Seeded: `state.md`. Bump `VERSION`, add the `CHANGELOG.md` and `MIGRATIONS.md` sections, and snapshot `pack/templates/history/0.15.0/`.
- **0.16.0:** § 7.
- **Milestones:** #24 moves into 0.15.0 scope. #13, #25, and #26 move to 0.17.0. The owner makes the milestone changes on GitHub.

## Calls made in this design

The owner decided: start with 0.15.0, the date is soft, the fix lane exists, the fix lane keeps test-first, Gate 3, and a written record, choice 1 B, choice 2 B, and the two-release split. On 2026-12-10 the owner also decided: the landing step updates the whole project state doc from the branch tip, with a note to refresh when main moves; and in PR flow, mainline is reached only through a PR.

Claude made these calls. Each one can be reversed in review:

1. The fix record is the summary, created at `/fix`. One durable doc per fix.
2. `/fix` stops after the contract is confirmed. `/build` runs the cycles.
3. The fix lane keeps Gate 1 and skips Gate 2. Amended 2026-12-14: Gate 2 runs one check, contract coverage.
4. The fix record carries a one-line threat model for Gate 3.
5. One `Source:` field, not a separate `Issue:` field.
6. The project state doc is never created by the pack and is always confirmed.
7. ADR acceptance covers ADRs that the branch introduced. Other Proposed ADRs need the user's answer. PR flow writes `Accepted in #N` with no date.
8. The landing writes share the PR-creation confirmation.
9. `/record-merge` is the name. It takes explicit PR refs, runs no gates, and says so.
10. The STE Issue 9 pin rides in 0.15.0.
11. This doc says "the brownfield target" and does not name the project.
12. Ledger closure is read from the first word of the Status cell. The fixed first-word vocabulary moves from 0.16.0 into 0.15.0.
13. In PR flow, the summary gets `pr: "#N"` at landing and no `merged:` date.
14. A fix PR says `Closes #N` for each issue source. This one tracker write moves into 0.15.0.
15. `/record-merge` has a backfill mode for lifecycle PRs merged before 0.15.0.
16. The fix record carries `owned_files`, and the drift hook reads it.
17. The `state.md` clear moves to the next lane's first commit (§ 6a). Closeout in PR flow writes nothing to mainline.
18. Staleness is tested with `git merge-base --is-ancestor`, with no stored value. The note goes in the PR body.
19. `/record-merge` opens a records PR, and one records PR can batch several merged PRs.
20. A missed landing write is reported at closeout and carried by `/record-merge`, not by a mainline commit.

## Left to the builder

- The exact wording and the placement of each new section.
- The full list of `spec`/`plan` assumptions in `/checkpoint`, `/pr-review`, and `documenter`, and the fix-lane answer for each one.
- The contents of the fix variant of the summary checklist.
- The final name list for the state-doc scan.
- Whether to add a unit test that checks that each `**Field:**` line in `state.md.template` has a field doc.
- How the drift hook stays silent on mainline when `state.md` names a merged feature. One option: stay silent when the current branch differs from `Active branch`. Add the case to `tests/test_doc_drift_detector.py`.
- The section numbering and wording of `docs/validation/slice-17.md`.
