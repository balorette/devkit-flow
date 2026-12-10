---
description: Execute one step of the approved plan under TDD discipline. Reads `.claude/state.md` to find the active feature and the next step.
---

Drive the `engineer` skill through **exactly one** plan step. One `/build` invocation completes one step and then pauses for the user.

## Preconditions

Before doing anything:

1. Read `.claude/state.md`.
2. Verify all of the following — if any is false, **stop and report what is missing** (do not work around it):
   - `Active feature` is not `none`.
   - The current branch matches `Active branch`. When the current branch is mainline, `state.md` names a lane that is not active on this branch. In PR flow, that is the last merged lane, which `/feature-start` § *Preconditions* reads as idle. Point the user at `/feature-start` or `/fix`.
   - Read `Lane:`. A missing `Lane:` line reads as `feature`.
   - For `Lane: feature`:
     - `Plan` points to an existing file.
     - The plan's front-matter contains `status: approved`.
     - `Next step` names a step in the plan.
   - For `Lane: fix`, replace the three plan checks with these:
     - `Summary` names the fix record, and its front-matter says `status: approved` or `status: approved (amended ...)`. A `/checkpoint` amendment writes the second form.
     - `Next step` names a `Contract <n>` item in the fix record.

### How state.md gets set up

The normal flow is `/feature-start` (sets `Active feature`, `Spec`, `Phase: spec-draft`) → user approves spec (flips spec front-matter `status` to `approved`) → `/plan` (sets `Plan`, `Phase: plan-draft`, `Next step: Step 1 — <name>`) → user approves plan (flips plan front-matter `status` to `approved`). At that point `/build` is runnable.

If `/feature-start` / `/plan` weren't used (hand-authored spec and plan), the user is responsible for state.md being populated the same way: `Active feature`, `Spec`, `Plan`, `Next step` all set, and both the spec and plan front-matter `status: approved`. Phase is descriptive — `/build` does not gate on it.

If state isn't set up that way, explain what's missing and stop.

## Run

Load the `engineer` skill. Execute its TDD loop against **only** the step named in `Next step`: red → green → refactor → verify → **commit and hand off**. The loop does not end at verify — the carrier that stages the step is its own section after it, and stopping at verify is how a step's writes go uncommitted. The engineer skill governs the discipline; this command just scopes the work to one step.

Hand off to the `tester` subagent in fresh context for the red phase, exactly as the engineer skill describes. **Do not pass implementation source to the tester** — only the spec, the current step's test list, and type signatures of code under test.

## After the step

The engineer skill's **Verify** and **Commit the step and hand off** sections govern the close-out (`.claude/state.md` update → commit proposal → pause). They are two sections, not one: Verify ends at the `state.md` update, and the commit proposal lives in the section after it. `/build` adds nothing beyond what the engineer skill already does; it just scopes the work to one step.

Fixed shape, end-of-step:

- `.claude/state.md` records the completed step and advances `Next step` (engineer Verify substep 4).
- A commit is proposed for the step's files; on confirmation it lands, on decline it surfaces for the user to handle (engineer *Commit the step and hand off*, substep 5). Never `git add -A` — stage only the step's files.
- Control returns to the user. The next `/build` invocation picks up the new `Next step`.

In the fix lane, the fix record's contract items take the place of plan steps. Each `/build` runs one item. After the last item, Verify sets `Next step: — (ready for /feature-merge)`.

If the plan is finished, leave `Phase: building` until `/feature-merge` clears it. Do not flip Phase to `idle` from `/build` — the merge gate hasn't run yet.

## Halt conditions

Stop and surface to the user (do not auto-recover) if:

- The `tester` returns findings instead of tests.
- The `tester` returns **nothing**, and `.claude/references/subagent-degraded-mode.md` § *Detect* has been worked without finding its output. Surface the trade named in § *Decide*; do not write the step's tests in the main loop without saying so and recording it.
- Red tests pass on first run.
- Green tests regress after a refactor and the cause is not obvious after working the engineer skill's *When something breaks* procedure. "Not obvious" means a stated hypothesis has failed, not that the answer wasn't immediate.
- The linter or type-checker reports an issue that cannot be resolved within the current step.
- A precondition is violated mid-run.
- The engineer's proposed commit cannot be staged (e.g., a file the engineer expected to exist isn't present, or `git add` errors out). Surface the failure; do not work around it by staging a different file set or by skipping the commit.
