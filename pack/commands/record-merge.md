---
description: Record merged PRs that skipped `/feature-merge`, or backfill the records that an older lifecycle PR missed. Propose each write. Write the confirmed ones on a records branch and open one records PR. Runs no gates. Never writes `.claude/state.md`. Not gated on an active feature.
---

Write the records of PRs that merged outside the landing step. One run can carry several merged PRs. It writes their records on one records branch and opens one records PR.

`/record-merge` is housekeeping. It runs in any phase, because it never writes `.claude/state.md`. A records PR that edits that file conflicts with every lane branch in flight, because each lane branch edits it too.

`.claude/references/landing-records.md` holds the landing procedure. This command cites that file. Do not restate it.

Each PR gets one of two modes. Phase A chooses the mode.

- **Backfill.** `/feature-merge` ran on the PR, and its summary exists. The merge did not carry every landing write. Most often the PR predates the landing step. Propose only the landing writes that the PR missed.
- **Record.** The pack had no part in the PR. Propose a short summary and the landing writes.

**This command runs no gates.** A record-mode summary says so in its first line. Never write text that implies that a pack gate or a pack review read the code.

## Arguments

The user types `/record-merge <PR> [<PR> ...]`. Each PR takes one of four forms.

| Form | Example | Pass it to `gh` as |
|---|---|---|
| Number | `191` | `191` |
| `#N` | `#191` | `191`. Never pass the `#` to the shell, because the shell reads it as the start of a comment. |
| PR in another repo | `owner/repo#191` | `191 -R owner/repo`, as `/feature-merge` § *Preconditions* normalizes it |
| URL | `https://github.com/owner/repo/pull/191` | the URL, unchanged |

Below, `<ref>` is the normalized form and `#<n>` is the PR's number. When the user gives no PR, ask for one. When a ref matches none of these forms, ask what it names.

## Preconditions

Before you do anything visible to the user, run these checks. When a check fails, stop and report what blocks. Do not bypass it.

1. **Mainline.** The current branch is mainline. Read its name from the `CLAUDE.md` conventions. The default is `main`. Below, `<mainline>` names it.
2. **Clean tracked tree.** Run `git diff --quiet && git diff --cached --quiet`. When it fails, report what is uncommitted.
3. **Pull.** Run `git pull --ff-only`.
   - When the pull fails, report its error and stop. Do not merge, rebase, or reset on the user's behalf. Tell the user to update `<mainline>` and run `/record-merge` again.
   - When the repo has no remote, skip the pull and say so.
4. **Each PR merged.** For each PR, run `gh pr view <ref> --json state,mergedAt,headRefName,baseRefName,title,url`.
   - When `gh` is missing or not authenticated, stop. Tell the user which one. This command reads each PR through `gh`.
   - When `gh pr view` fails for another reason, report the error. Ask the user whether to retry or to drop the PR from this run. Never read a failure as "not merged".
   - When `state` is not `MERGED`, report the PR and drop it from this run.
   - When `baseRefName` is not `<mainline>`, report the PR and drop it. Its records would describe another branch.
5. **The active lane's PR.** Read the `Active branch` field of `.claude/state.md`. Read no other field. Never write the file. When the file or the field is absent, skip this check.
   - When a PR's head branch is `Active branch`, ask whether `/feature-merge` closeout already ran for that PR.
   - When closeout did not run, refuse the PR. `/feature-merge` runs the closeout for it. Tell the user to run `/feature-merge` first.
   - When closeout ran, keep the PR. Closeout proposes `/record-merge #<n>` when a record is missing. Phase A uses backfill mode for this PR, and check 7 does not skip it.
6. **Records PRs.** When a PR's title starts with `/record-merge:`, drop it and say so. That PR carries records only.
7. **Already cited.** Resolve the summaries directory per `.claude/references/artifact-locations.md` § *Resolve*, for summaries only.
   - Defer its § *Record* write to Phase C. A `CLAUDE.md` write here would land on `<mainline>`.
   - Read each summary in that directory. When a summary holds `pr: "#<n>"` in its front-matter, or links to the PR's `url`, skip the PR. Name the summary that cites it.

When no PR remains, stop. Report each PR with the reason that this run dropped, refused, or skipped it.

## Run

Load the `documenter` skill. Its propose-before-writing discipline governs every write in this command.

Phases A and B read and propose. They write nothing, so a stop in either phase leaves `<mainline>` clean. Phase C writes only the items that the user confirmed in Phase B.

### Phase A — Read

Read every PR before you propose a write.

1. **Flow.** Decide the flow per `/feature-merge` § *Flow detection*. In PR flow, Phase C writes on a records branch. In local-merge flow, Phase C writes on `<mainline>`.
   - Every PR in this run has a number, in both flows. Use the PR-flow form of each landing write. The flow decides only where the commit lands.
2. **PR fields.** For each PR, run `gh pr view <ref> --json number,title,body,url,mergedAt,files,closingIssuesReferences`.
3. **Change set.** For each PR, read the change set from `gh pr diff <ref>`. `.claude/references/landing-records.md` § *Inputs and order* defines its base side and its head side.
   - When `gh pr diff` fails, report the error and ask. Never read a failure as an empty change set.
4. **Ledger IDs.** Find the findings ledger per the `documenter` skill's § *The findings ledger*. Match each token in the PR's title and body against the ledger's ID column. Keep each token that names a row.
   - When the project keeps no ledger, say so. Propose no ledger writes in this run.
5. **Introduced ADRs.** Find each ADR that the change set introduced, per `.claude/references/landing-records.md` § *ADR acceptance*, item 1.
6. **Mode.** Take the PR's slug from its head branch name, after the last `/`. When the name has no `/`, the slug is the whole name. Then use the first rule that matches.
   1. When *Preconditions* check 5 kept the PR, use backfill mode.
   2. When a summary's `feature:` front-matter equals the slug, use backfill mode. That file is the PR's summary.
   3. When `<mainline>` holds a closeout commit for the slug after the merge, use backfill mode. Find it with `git log <mainline> --since=<mergedAt> --fixed-strings --grep="/feature-merge: closeout (<slug> merged)" --oneline`.
   4. Otherwise, use record mode.

   Two cases need the user.
   - When more than one summary's `feature:` equals the slug, list them. Ask which one is the PR's summary.
   - When a backfill PR has no summary whose `feature:` equals the slug, ask the user for its path. Never write a second summary.

**Writes:** none. Phase C writes the `CLAUDE.md` record that *Preconditions* check 7 defers.

### Phase B — Propose

Propose every write for every PR as one batch. The `documenter` skill's § *The cardinal discipline* covers a multi-doc batch.

For each PR, run the landing sections below with `#<n>` set to that PR. They are sections of `.claude/references/landing-records.md`. Read each record as it stands on `<mainline>` now. Each section proposes only what is missing there.

**Backfill mode.** For each backfill PR, run these sections in order.

1. § *Summary citation*, on the summary that Phase A found.
2. § *Ledger citations*.
3. § *ADR acceptance*. Its named ADRs come from that summary's `related_adrs`.

Do not propose a second summary. Do not propose the "no gates ran" line. `/feature-merge` ran its gates on this PR.

Change nothing else in the summary. The `documenter` skill keeps an old summary unchanged. The citation is the one exception, because it adds a reference and changes no statement.

**Record mode.** For each record PR, propose these items.

1. **The summary.** Use the fix-summary shape in the `documenter` skill's § *The fix record*, with these changes.
   - **Path.** Write it at `<summaries dir>/YYYY-MM-DD-<slug>.md`, per `.claude/references/artifact-locations.md` § *Name*. Use today's date. Confirm the slug with the user.
   - **Existing file.** When a file already exists at that path, stop and report it. The user decides whether to rename, replace, or abandon.
   - **Front-matter.** Write `feature: <slug>`, `pr: "#<n>"`, `source:`, and `related_adrs:`. `source:` lists the ledger IDs that Phase A found and each issue in `closingIssuesReferences`. Quote each issue ref, as in `"#157"`. `related_adrs:` lists the ADRs that the change set introduced.
   - **Omitted keys.** Omit `lane`, `owned_files`, and `status`. No lane ran, and nobody approved a contract.
   - **Title.** Write a `#` heading from the PR's title.
   - **First line.** Write this line as the first line after the title, exactly: `Recorded after merge. No pack gates ran on this change.`
   - **Link line.** Write the link line from `.claude/references/landing-records.md` § *Summary citation*, step 3, as the next paragraph.
   - **`## What shipped`.** Write two or three sentences from the PR body and the change set.
   - **`## Closed`.** List each ledger row with its new Status. List each issue that closed.
   - **Issue state.** Read each issue in `closingIssuesReferences` with `gh issue view <number> --json state`. Add `-R owner/repo` for an issue in another repo. List an issue as closed only when its state is `CLOSED`.
   - **Omitted sections.** Omit *Tests that reproduce*, *Security review notes*, and *Review notes*. This PR had no contract, no gate, and no pack review.
2. **Claim check.** Check each claim in the summary before you show it, per the `documenter` skill's § *The cardinal discipline*, step 2.
   - For a claim about the code, cite `file:line` from the change set.
   - When only the PR body states a claim, say that the PR body states it. Do not present it as a fact that the pack checked.
3. **Ledger rows.** Run § *Ledger citations* for the rows that the change set closed. For each row that Phase A found and the change set did not close, propose a closure with `(#<n>)`. Use the Status vocabulary in the `documenter` skill's § *The findings ledger*.
   - Show the PR text that names the row. Say whether the change set touches the row's *Where* location.
   - Recommend `closed` or `partly closed`. The user decides, because no gate checked the fix.
   - When the row already reads `closed` on `<mainline>`, show it. Ask whether `#<n>` closed it. When the user says yes, propose the citation per § *Ledger citations*.
4. **ADR acceptance.** Run § *ADR acceptance* for the ADRs that the change set introduced.

**The project state doc, in both modes.** After the per-PR items, run § *Project state doc* once for the whole run.

- Name each PR of this run in the delta.
- Measure each value on `<mainline>` after the pull. Name `<mainline>` and its short SHA beside each value. The merge already happened, so this replaces the branch and SHA that the `documenter` skill's § *Project state doc updates* names.
- When that section resolves the doc, defer its `CLAUDE.md` record to Phase C.

**The records branch.** In PR flow, propose a branch name. Use the branch convention in the `CLAUDE.md` conventions. When it names none, use `records/<YYYY-MM-DD>` with today's date.

- When the branch already exists, report it. Ask the user for another name.

**Show and wait.** Show the batch as a numbered list, one item for each write.

1. Group the items by PR. Name the mode of each PR.
2. Add the project state doc delta and the branch name at the end.
3. Wait for the user to confirm each item. When the user corrects an item, revise it and show it again.

Phase C writes only the confirmed items. When the user confirms no item, stop and report that nothing was written.

**Writes:** none. The confirmed items stay in the conversation until Phase C writes them.

### Phase C — Write on a records branch

Start this phase only after the user confirms at least one item in Phase B.

1. **Branch.** In PR flow, run `git checkout -b <branch>` with the name that Phase B confirmed. Never write on `<mainline>` in PR flow. In local-merge flow, stay on `<mainline>`.
2. **Deferred records.** Write the `CLAUDE.md` records that earlier steps deferred.
   - Record the summaries location when *Preconditions* check 7 settled a location that `CLAUDE.md` did not name. Follow `.claude/references/artifact-locations.md` § *Record*.
   - Record the `Project state doc:` line when Phase B resolved the doc.
3. **Items.** Write each confirmed item as Phase B showed it. When the summaries directory does not exist, create it.
4. **`state.md`.** Do not touch `.claude/state.md`. A records PR that edits it conflicts with every lane branch in flight.

**Writes:** each record-mode summary, at its dated path in the summaries directory · each backfill summary (the `pr:` key and the link line) · the findings ledger (closures and PR citations in Status cells) · each ADR file, or the decisions log (the status value) · the project state doc (a delta, when the project keeps one) · the `CLAUDE.md` conventions entries for the summaries location and the `Project state doc:` record, when step 2 wrote them. Never `.claude/state.md`.

### Phase D — Commit and open the records PR

1. **Stage.** Read the `**Writes:**` lines of the phases that ran. Stage the union of what they declare. Phases A and B declare none, so every file comes from Phase C.
   - Stage each file by its path. Never use `git add -A` or `git add .`.
   - Never stage `.claude/state.md`.
2. **Commit.** Propose one commit with the subject `/record-merge: #<n>`. For several PRs, list each number in ascending order, as in `/record-merge: #<n>, #<m>`. In the body, write one line for each PR with its mode.
   - Wait for the user to confirm. When the user declines, leave the proposal visible. Report the files as uncommitted, and stop.
3. **Records PR, in PR flow.** Propose two operations in one message.
   - The push: `git push -u origin <branch>`.
   - The PR: `gh pr create --title "<commit subject>" --body-file <file>`. Build the body with the headings in `.claude/references/agent-report.md`.
   - In the body, list each PR, its mode, and each record written for it. Say that this PR carries records and no code. For each record-mode PR, say that no pack gates ran on it.

   Wait for the user to confirm. A PR is visible to the whole team.
4. **Local-merge flow.** The commit lands on `<mainline>`. Do not push. The user pushes `<mainline>`, as in `/feature-merge`.
5. **Return.** In PR flow, after the PR opens, run `git checkout <mainline>`. The next `/feature-start` or `/fix` starts there.
6. **Report.** Report to the user in one short message:
   - each PR with its mode, or the reason that this run dropped, refused, or skipped it,
   - the records branch, or `<mainline>` in local-merge flow,
   - the commit status: committed, declined, or nothing to commit,
   - the records PR URL, or that the user declined the push.

## Halt conditions

When any of these occurs, stop and report it to the user. Do not recover on your own.

- A precondition fails: the wrong branch, uncommitted tracked changes, or a failed pull.
- `gh` is missing or not authenticated.
- No PR remains after the preconditions.
- `gh pr view` or `gh pr diff` fails, and the user has not answered.
- A backfill PR has no summary, and the user names none.
- A record-mode summary already exists at its dated path.
- A summary's `pr:` names a different PR. § *Summary citation* stops there and asks.
- The records branch already exists, and the user names no other branch.
- The proposed commit cannot be staged. For example, a declared file is not on disk, or `git add` fails.
