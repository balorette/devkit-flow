# Landing records

Used by: `/feature-merge` (*Land the records*, *After the merge*), `/pr-review` (Phase A, § *Stale records*), `/record-merge`.

A merge makes four records true:

1. The PR citation in the summary.
2. The PR citation in each ledger row that the branch closed.
3. The status of each ADR that the merge accepts.
4. The project state doc, when the project keeps one.

Write them on the branch before the merge. Then they arrive on mainline with the merge. This file is the one copy of how to write them, how to check them, and how to tell when they are stale. Cite it. Do not restate it.

## Inputs and order

- **`#<n>`** is the PR whose records you write. In `/feature-merge`, it is the PR that `gh pr create` returned. In `/record-merge`, it is the merged PR that you record.
- **`<ref>`** is how you pass that PR to `gh`. The caller gives it in a normalized form: the number, `<number> -R owner/repo`, or the PR URL. Pass `<ref>` to every `gh pr` command in this file. Never rebuild it from `#<n>`. A bare number selects a PR in the checkout's own repo, and that can be another PR. Write `#<n>` in the records.
- **`<mainline>`** is the branch that the PR merges into.
- **The change set** is what the PR changes. It has a base side and a head side. The sections below name only the sides.
  - On the branch, before the merge, run `git fetch origin <mainline>` first. The base side is `git merge-base origin/<mainline> HEAD`. The head side is `HEAD`. Read the change set from `git diff origin/<mainline>...HEAD`. Never use the local `<mainline>`. It can be older than `origin/<mainline>`. Then the change set holds other PRs' changes.
  - When the repo has no `origin` remote, the flow is local-merge. Skip the fetch. Use the local `<mainline>` in place of `origin/<mainline>`. It is the only mainline.
  - After the merge, `git merge-base` no longer isolates the PR. Read the change set from `gh pr diff <ref>`. A removed line is the base side. An added line is the head side.

Run §§ *Summary citation*, *Ledger citations*, *ADR acceptance*, and *Project state doc* in that order. Each section writes only what is missing. A second run on an unchanged tip writes nothing.

**Propose before you write.** Show every write. Wait for the user to confirm. `/feature-merge` adds the landing writes to its PR-creation proposal, with `#<n>` as a placeholder. The user confirms both at once.

**Local-merge flow.** There is no `#<n>`. Skip § *Summary citation* and § *Ledger citations*. Run § *ADR acceptance* and § *Project state doc*. § *Verify* and § *Stale records* do not apply.

**The caller declares the writes.** The caller names each write below in its `**Writes:**` line. The caller's commit stages each one.

- the summary, or the fix record in the fix lane
- the findings ledger
- each ADR file, or the decisions log
- the project state doc
- `CLAUDE.md`, when § *Project state doc* writes its record

## Summary citation

Skip this section in local-merge flow. There the summary keeps its `merged:` date.

1. Open the summary. `/feature-merge` reads its path from `state.md`'s `Summary:` field. `/record-merge` opens the summary that it found or wrote for the PR. In the fix lane, `Summary:` names the fix record. Treat it as the summary.
2. Add `pr: "#<n>"` to the front-matter, after the `feature:` key. Do not add a `merged:` key.
3. Add the link line `**PR:** [#<n>](<url>)` under the title heading, as its own paragraph. Read `<url>` from `gh pr view <ref> --json url`.

When the front-matter already holds `pr: "#<n>"`, skip step 2. When the link line is present, skip step 3. When `pr:` names a different PR, stop and ask.

## Ledger citations

Skip this section in local-merge flow. When the project keeps no findings ledger, skip this section. Say so. The ledger's location is discovered, per the `documenter` skill's § *The findings ledger*.

**Which rows count.** Read only the first word of each row's Status cell.

1. Trim the cell. Then strip leading `*`, `_`, and `` ` `` characters.
2. Read the first word. A word is a run of letters. Ignore case. Read `partly closed` as one status. Never count a match after the first word.
3. Match each row across the two sides of the change set by its ID, the first cell.
4. Count a row when both of these are true:
   - On the head side, its first word is `closed` or `partly`.
   - On the base side, its first word was something else, or the row was absent.
5. **A row that stays `partly closed`.** When its first word is `partly` on both sides, and the trimmed Status cell changed, the branch may have closed another part of the row. The change can also be a note only, such as a Gate 3 regrade. Show both sides of the row. Ask the user whether this PR closed another part. The default answer is no. When the user says yes, the row counts. Do not ask about a row in the fix record's `## Closed` section. The user confirmed that closure at closeout, so it counts.

Examples:

- `**partly closed (#150)**: parser half closed; CLI half open` reads as `partly closed`.
- `open, closed in part by the parser fix` reads as `open`. The later "closed" does not count.
- A new row that starts `open` does not count. It gets no citation in Status.
- `partly closed (#150): parser half closed; CLI half open` on the base side and `partly closed (#150): parser and CLI closed; config open` on the head side is a step-5 question.

**The write.** Append ` (#<n>)` after the status words.

- `closed` becomes `closed (#191)`.
- `**partly closed**: parser half closed` becomes `**partly closed (#191)**: parser half closed`. When emphasis wraps the status words, put the citation inside it.
- When the status words already cite a PR, add `#<n>` to that citation. `closed (#150)` becomes `closed (#150, #191)`.
- Keep the rest of the cell unchanged.

When a row's citation already names `#<n>`, skip it. A row that a writer closed during review already cites the PR.

## ADR acceptance

**Which ADRs.**

1. **Introduced ADRs.** Find each ADR definition that the change set adds. A definition is a heading or a filename, per `.claude/references/adr-registry.md` § *Rank definitions above mentions*. An added heading line counts. A new file whose name is a definition counts. Keep each one whose status on the head side is Proposed. Propose Accepted for each one. Skip an ADR with any other status, such as `Rejected in #<n>`. Review reversed it, per the `documenter` skill's § *Status and lifecycle handling*.
2. **Named ADRs.** Read the summary's `related_adrs`. A Proposed ADR there that the change set did not introduce is a named ADR. Ask the user, per named ADR, whether this merge accepts it. The default answer is no.

**The write.** The `documenter` skill's § *Status and lifecycle handling* allows this edit.

- Change the status value only. Keep the field name, its markup, and the registry's format.
- In PR flow, write `Accepted in #<n>`. Do not add a date.
- In local-merge flow, write `Accepted <YYYY-MM-DD>`. Use today's date.
- Example: `**Status:** Proposed` becomes `**Status:** Accepted in #191`.

Both registry shapes work the same way. In a registry with one file per ADR, edit that file's status line. In one log with a heading per ADR, edit the status line under that heading.

When no ADR is accepted, change nothing.

## Project state doc

1. Read the `Project state doc:` record in `CLAUDE.md` conventions.
2. When no record exists, resolve the doc per `.claude/references/artifact-locations.md` § *The project state doc*. That step writes the `CLAUDE.md` record. The caller declares that write.
3. When the record says `none`, skip this section. Say "no project state doc recorded".
4. Otherwise, propose a delta per the `documenter` skill's § *Project state doc updates*.

Never create the doc. On a rerun, measure again from the new tip. Propose only the values that changed.

## Verify

Run this in PR flow, after the merge. Switch to `<mainline>` first. Then run `git pull`. This section writes nothing.

The caller names `#<n>`, `<ref>`, and the summary path.

1. Read the change set from `gh pr diff <ref>`. When `gh` fails, report the error and ask. Never read a failure as "all present".
2. Read each record on `<mainline>`:
   - **Summary citation.** The summary holds `pr: "#<n>"` and the link line.
   - **Ledger citations.** Each row that § *Ledger citations* step 4 counts in the change set cites `#<n>`. Do not check a row that stays `partly closed`. Its default answer is no.
   - **ADR acceptance.** Each ADR that the change set introduced reads `Accepted in #<n>`. An introduced ADR that still reads Proposed is missing. An introduced ADR with a rejected value, such as `Rejected in #<n>`, is none expected. Any other status is unexpected, such as `Accepted in` another PR or a placeholder. Report it with its status, and do not count it as present. Do not check named ADRs. Their default answer is no.
   - **Project state doc.** The doc names `#<n>`. When the record says `none`, report "no project state doc recorded".
3. Report each record as present, missing, none expected, or unexpected. Report none expected when no row counts, when no introduced ADR needs acceptance, or when no state doc is recorded.
4. When a record is missing, do not write it on `<mainline>`. The caller reports it and proposes `/record-merge` for the PR. Name the PR by its URL or as `owner/repo#<n>`, so that `/record-merge` reads the right repo.

## Stale records

The landing step measures whole-project facts from the branch tip, such as counts and baselines. When another PR merges into `<mainline>` first, those facts are stale.

**The test.** It needs no stored value.

1. Run `git fetch origin <mainline>`.
2. Run `git merge-base --is-ancestor origin/<mainline> HEAD`.
3. Read the exit code. Exit 0 means the records are current. Exit 1 means the records are stale.
4. When the exit code is another value, the test did not run. Report the error. Never read it as current.

**When to run the test.** Run it on every `in-review` pass while the PR is open. Run it before any gate runs. `/feature-merge` runs it on a quiet rerun and on a gate rerun. `/pr-review` runs it in Phase A.

**When the records are stale:**

1. Report that `<mainline>` moved after the records were measured.
2. Propose to merge `origin/<mainline>` into the branch and push it. When `CLAUDE.md` names another update method, use that method. Wait for the user to confirm.
3. When the update conflicts on `.claude/state.md`, keep the branch's copy. Each lane branch owns its `state.md`. Mainline's copy names another feature.
4. After the push, the content differs from `Gated baseline`. The next `/feature-merge` run then gates the new content and runs the landing step again.

**The PR body note.** Add this line to the PR body. Replace `<mainline>` and `<sha>` with their values.

```text
The records in this PR were measured against <mainline> at <sha>. If <mainline> moves before you merge, update this branch and run /feature-merge again.
```

`<sha>` is the short SHA of `git merge-base origin/<mainline> HEAD`. Run `git fetch origin <mainline>` before you read it. When the records are current, that SHA is the tip of `origin/<mainline>`.

A branch update changes `<sha>`. On the rerun after the update, read the body with `gh pr view <ref> --json body`. Replace the note line only. Propose `gh pr edit <ref> --body-file <file>`. Wait for the user to confirm.
