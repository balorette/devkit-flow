# devkit

A Claude Code skill-pack that enforces a specific engineering shape on a project: spec-first feature work, TDD-driven implementation, branch-per-feature with three closeout gates (tests → docs reconciliation → security review), and living documentation that the pack keeps current via a `PostToolUse` drift-detection hook.

It composes Claude Code's native primitives — subagents, skills, slash commands, hooks, `CLAUDE.md` — rather than building a parallel framework. Nothing here re-implements what Claude Code already does.

## Status

**0.14.0 is the first tagged release.** Tag `v0.14.0` is the supported pin. The pack ships the STE writing standard for durable agent files (`ste-writing`).

The six core slices ran end to end on [Enterprise Agent](#dogfood-target). A later stranger install (2026-09-09, Windows) ran a small CLI through spec, plan, TDD, three subagents, and a three-gate merge. 0.13.1 fixed the installer defects from that run. The report is `docs/validation/user-feedback.md`.

`/feature-merge` closeout ran after that report. Under 0.13.0, Astraeus completed the readiness-attestation closeout and the onecall4-forecast closeout.

Two process gaps stay open. See `docs/validation/user-feedback.md`.

- A tester finding can be triaged and then vanish. Nothing writes a receipt that it landed.
- Acceptance mapping ties a criterion to a plan step. The mapping does not check that a test runs the criterion as written.

Other limits:

- Dogfood covers two projects. One of them is a single small feature. Other stacks still have no dogfood.
- 0.13.1 fixed the Windows installer defects. CI runs the suite on `windows-latest`. Windows still has no workflow-command run.
- Polish items are recorded in `docs/validation/slice-6.md` Findings 5–7.

## Requirements

- **Claude Code** (CLI, desktop, or IDE extension — anything that loads `.claude/skills/`, `.claude/agents/`, `.claude/commands/`, and `.claude/hooks/`).
- **Python 3.9+** — the drift-detection hook and the installer's helper are stdlib-only Python. The floor is set by the hook, which uses `str.removeprefix`. The installer accepts `python3`, `python`, or `py -3`, so a python.org Windows install (which provides `python.exe` and `py.exe` but no `python3.exe`) works without a shim.
- **Bash** — the installer is a bash script. On Windows, Git Bash.
- **git** — every workflow command assumes a git repo with a mainline branch (`main` or `master`). When the target is not a git work tree, the installer prints a warning and continues. `/feature-start` and the other workflow commands do not run until you `git init` the target and a mainline branch (`main` or `master`) exists.

## Install

Tags are the supported way to pin a version. `v0.14.0` is the first tag. Check out a tag before you run `install.sh`.

```bash
git clone --branch v0.14.0 https://github.com/balorette/devkit-flow.git
cd devkit-flow
./install.sh /path/to/your/project --project-name "your-project" --description "One-line description."
```

In a clone you already have, fetch the tags and check out the tag:

```bash
git fetch --tags && git checkout v0.14.0
```

Use the same commands with a later tag when that tag exists. `0.14.1` is not tagged yet.

Flags:

- `--project-name NAME` — fills `{{PROJECT_NAME}}` in `CLAUDE.md` (default: target dir basename).
- `--description TEXT` — fills `{{ONE_LINE_PROJECT_DESCRIPTION}}` (default: a placeholder you're prompted to edit).
- `--mainline BRANCH` — overrides the auto-detected default branch. Detection prefers `origin/HEAD`, then a local `main` or `master`, and only falls back to the checked-out branch — installing while a feature branch is checked out must not record that branch as the project's mainline.
- `--force` — in update mode, overwrite locally-modified files (with backup).
- `--dry-run` — show the plan and exit without writing.
- `--yes` — accept prompts without asking. This applies the update plan, and appends the CLAUDE.md orientation reference when that prompt would have been shown. Pass `--yes` when stdin is not a terminal. Without it, the installer exits with an error that names `--yes` instead of waiting on a prompt.
- `--claude-md-only` — skip the pack file install; only re-run the CLAUDE.md handling step (preview + Y/n prompt to add the orientation reference). For richer reconciliation — heading renames, semantic equivalence, partial overlap — use the `/claude-md-merge` slash command from a Claude Code session instead.

Target dir defaults to the current directory if omitted. The script is idempotent — re-running it on an already-installed target switches to update mode (see below).

**Commit the install before you run anything.** `/feature-start`'s first precondition is a clean working tree, and the files the installer just wrote are what's dirtying it — so without this, your first workflow command fails on your previous command's output. The installer prints the exact commands; the short version:

```bash
cd /path/to/your/project
git add .claude CLAUDE.md .gitignore && git commit -m "chore: install devkit"
```

(`.gitignore` is in there because the installer appends `__pycache__/` and `*.pyc` to it. Leave it out and the tree is still dirty.)

### What `install.sh` does (fresh install)

1. Copies `pack/{skills,agents,commands,hooks,references}/*` into `<target>/.claude/`.
2. Copies `pack/devkit-orientation.md` into `<target>/.claude/devkit-orientation.md` (pack-owned reference doc; see below).
3. Sets the executable bit on `.claude/hooks/doc-drift-detector.py`.
4. Merges `pack/hooks/settings.json.fragment` into `<target>/.claude/settings.json` (creates it if missing; otherwise appends the hook entry without duplicating).
5. Copies `pack/state.md.template` to `<target>/.claude/state.md` — **only if missing** (won't clobber an active project state).
6. Handles `<target>/CLAUDE.md` (see the next subsection for the three cases).
7. Appends `__pycache__/` and `*.pyc` to `<target>/.gitignore` if absent.
8. Writes `<target>/.claude/.devkit-manifest.json` (file hashes for future-update planning) and `<target>/.claude/.devkit-version`.

After install, edit `CLAUDE.md`'s `{{LIST_PROJECT_CONVENTIONS_HERE}}` slot with your project's load-bearing conventions (language + version, test runner, framework, style rules, branch naming).

### How `CLAUDE.md` is handled

The pack's bulky orientation content (workflow commands, memory layout, commit cadence, automated guards) lives in **`.claude/devkit-orientation.md`** — a pack-owned file that updates with each pack version. `CLAUDE.md` itself stays small and project-owned, and only needs a one-line reference to the orientation file so Claude Code loads it during memory orient.

The installer handles three cases on fresh install:

| Case | Behavior |
|---|---|
| No existing `CLAUDE.md` | Stamp the slim `CLAUDE.md.template` (title + description + conventions slot + orientation reference + "when in doubt" pointer). |
| Existing `CLAUDE.md`, reference already present | Leave untouched. |
| Existing `CLAUDE.md`, reference missing | Print the recommended one-line reference, **show a diff-style preview** of the proposed append (last 3 lines, current vs after), and **ask** whether to append it to the end of your `CLAUDE.md`. Accept ⇒ appended. Decline ⇒ left alone; re-run later with `--claude-md-only`, or use `/claude-md-merge` (see below) for a structured section-by-section reconciliation. |

The reference line itself:

```markdown
> **devkit pack:** see `.claude/devkit-orientation.md` for the pack's workflow commands, memory layout, commit cadence, and automated guards.
```

Future pack updates rewrite `.claude/devkit-orientation.md` automatically (with customization detection — see the update mode section below). Your `CLAUDE.md` is never re-touched after install.

**Re-entering the CLAUDE.md step.** Two re-entry paths exist for any state beyond the simple "append one line at the bottom" case:

- **`./install.sh /path/to/your/project --claude-md-only`** — re-runs only the CLAUDE.md handling. Same preview + Y/n prompt as fresh install. Useful for users who declined the prompt the first time, or for updates where the template gained content.
- **`/claude-md-merge`** (Claude Code slash command, shipped with the pack) — the messy-case path. Walks the existing `CLAUDE.md` against the canonical structure (title, description, *How to read this project*, orientation reference, *Project conventions*, *When in doubt*); detects sections that are present, equivalent under a different heading, or partial; and proposes section-by-section merges following the documenter skill's *propose before writing* discipline. Idempotent. Use this when an existing `CLAUDE.md` has overlapping content the installer's append can't handle thoughtfully.

### Updating to a new pack version

When the pack moves to a new version, re-run the install script against the same target:

```bash
cd /path/to/devkit && git pull
./install.sh /path/to/your/project --project-name "your-project"
```

To move a pin from one tag to a newer tag, check out that tag instead of pulling `main`:

```bash
git fetch --tags && git checkout v0.14.0
```

The installer detects the existing `.devkit-manifest.json` and switches to **update mode**: it computes a per-file plan, shows you a summary (counts + new/updated/skipped lists), then asks for confirmation before writing. Pass `--yes` to accept that plan when stdin is not a terminal.

| Plan verb | Meaning | Default action |
|---|---|---|
| `UPDATE`    | File exists in target; matches what we installed; safe to overwrite with new pack version. | overwrite |
| `NEW`       | File doesn't exist in target (added in this pack version). | install |
| `SKIP`      | File exists in target but differs from what we installed — you customized it. | leave alone (pass `--force` to overwrite, with backup to `.claude/.devkit-bak/`) |
| `UNCHANGED` | Target file already matches the new pack — no-op. | nothing |
| `UNMANAGED` | Target has pack files but **no manifest**, so there's no record of what version installed them — "differs from the pack" can't be read as "you customized it". | report loudly, change nothing (`--force` overwrites, with backup) |

Templates (`CLAUDE.md.template`, `state.md.template`) are **never auto-overwritten** — the files they seeded (`CLAUDE.md`, `.claude/state.md`) are yours, and the installer will not write over your edits. That means **new fields do not arrive on their own.**

When a template changes, the installer names the pending work: apply the entries newer than your installed version from **`.claude/MIGRATIONS.md`**, which ships with the pack and is always current. Each entry says what to add, where, and why — a Claude Code session can apply them for you, proposing the edits before writing. `/claude-md-merge` handles the `CLAUDE.md` case structurally.

Use `--dry-run` first if you want to see exactly what would change before committing.

### Upgrade from 0.13 to 0.14

0.14.0 adds a writing-style reference and one paragraph in `CLAUDE.md`. The installer does not write that paragraph. Follow [Upgrade from 0.13 to 0.14](docs/upgrade-0.13-to-0.14.md). That page covers the tag, the dry-run, the paragraph, skipped files, and a project writing-style file.

### Manual install fallback

If the script doesn't fit your environment, copy `pack/skills/*`, `pack/agents/*`, `pack/commands/*`, and `pack/references/*` into the target's `.claude/` subdirectories; copy `pack/hooks/doc-drift-detector.py` to `.claude/hooks/` and `chmod +x` it; create or merge `.claude/settings.json` from `pack/hooks/settings.json.fragment`, replacing its `{{PYTHON}}` placeholder with whatever launches Python 3.9+ on your machine (`python3`, `python`, or `py -3`); copy `pack/state.md.template` to `.claude/state.md`; and start `CLAUDE.md` from `pack/CLAUDE.md.template`. Skipping the manifest is fine; you just lose customization detection on future updates.

## What you get

The pack ships 5 skills and 10 commands. The command count is 7 workflow commands plus 3 housekeeping commands.

| Component | Purpose |
|---|---|
| **Skills (5)** (`pack/skills/`) | `pm` (brainstorm-to-spec discipline + plan-time research), `engineer` (TDD loop + SOLID/Clean Arch + commit cadence), `documenter` (amends specs/plans/ADRs/state.md; authors summaries at merge), `grill-me` (interviews you until the decision tree is resolved), `ste-writing` (Simplified Technical English for durable agent files: instructions, plans, specs, PR bodies, and reports) |
| **Subagents** (`pack/agents/`) | `architect` (fresh-context architectural recommendations + ADR drafts), `tester` (fresh-context red-phase test authoring), `security-reviewer` (fresh-context security pass at merge), `conformance-reviewer` (fresh-context spec-vs-plan contradiction check, before the plan is approved) |
| **Slash commands (7)** (`pack/commands/`) | `/feature-start`, `/plan`, `/build`, `/checkpoint`, `/feature-merge`, `/pr-review` — one per workflow lifecycle phase. `/fix <ref> [<ref> ...]` — the fix lane: an issue or findings-ledger row becomes a contract and a fix branch, then `/build`, then `/feature-merge` |
| **Housekeeping commands (3)** (`pack/commands/`) | `/adopt` — bootstrap baseline memory (conventions + domain docs) when an existing codebase adopts the pack; `/claude-md-merge` — interactive reconciliation of an existing `CLAUDE.md` against the canonical devkit-compliant structure; `/record-merge <PR> [<PR> ...]` — record or backfill merged PRs through a records PR, and never touch `.claude/state.md`. None is gated on an active feature; all usable anytime. |
| **Hook** (`pack/hooks/`) | `doc-drift-detector.py` — `PostToolUse` warning when an edit touches files outside the active feature's `owned_files` glob (for a fix, the glob in the fix record). Silent when the current branch is not the active branch |
| **References** (`pack/references/`) | On-demand checklists and procedures cited from skills and commands (`adr-registry.md`, `agent-report.md`, `artifact-locations.md`, `claude-md-elements.md`, `clean-architecture-layers.md`, `evidence-and-uncertainty.md`, `findings-triage.md`, `landing-records.md`, `security-categories.md`, `solid-checklist.md`, `spec-and-plan-depth.md`, `subagent-degraded-mode.md`, `writing-style.md`). Not loaded automatically; opened when the skill or command that cites them points at them. One test asserts every path they cite resolves inside an install; another asserts this list names every file in the directory. |
| **Orientation doc** (`pack/devkit-orientation.md`) | Pack-owned reference: memory layout, workflow commands, commit cadence, automated guards. Installs to `.claude/devkit-orientation.md`; auto-updated; referenced from your `CLAUDE.md`. |
| **CLAUDE.md template** | Project-side: title, description, project-specific conventions slot, "when in doubt" pointer + one-line reference to the orientation doc. Slim — most pack content lives in the orientation doc, not here. |

## Adopting the pack into an existing project

On a greenfield project, durable memory grows feature by feature and you can go straight to `/feature-start`. On a **mature codebase**, that memory starts empty — and every orient phase in the pack (the `pm` skill's decomposition, `/plan`'s convention research, the `architect`'s contradiction check) expects it to exist. Bridge the gap once, after install:

- **`/adopt [<area>]`** — surveys the repo's conventions into `CLAUDE.md`'s *Project conventions* (with cited `file:line` evidence), discovers and confirms the existing domain map with you, and writes terse `docs/domains/<domain>.md` baselines (each with an *as-built rationale* subsection). It writes ADRs only for decisions you flag as load-bearing *and* reversible — it does not manufacture retroactive ones. Propose-before-write throughout; `state.md` stays idle. It's incremental and idempotent: the first run documents the spine, re-runs propose only deltas, and an optional `<area>` scopes the pass to one subsystem. Run it before your first `/feature-start`; rationale in `docs/design/0002-brownfield-adoption.md`.

  `/adopt` also **discovers what already exists** rather than assuming devkit's layout: where the project keeps its decision records and what the highest number is (so `/feature-start` never allocates a number that's already taken), and which CI commands actually gate a merge (so `/feature-merge` Gate 1 runs the project's definition of "tests pass" rather than its own). It writes into an existing `## Conventions` or `## Setup` section rather than demanding devkit's heading, and never writes inside a region owned by another tool. Rationale: `docs/design/0005-brownfield-portability.md`.

## Workflow walkthrough

A complete feature, end to end:

1. **`/feature-start "<short description>"`** — The `pm` skill brainstorms with you (visible, interactive), proposes a domain decomposition, drafts a typical-depth spec at `docs/specs/<slug>.md`, creates a `feature/<slug>` branch, and updates `.claude/state.md`. Invokes the `architect` subagent if a brainstorm surfaces a real architectural question. Proposes a commit (`spec: <slug> (draft)`) before pausing.
2. **Approve the spec.** You flip the spec's front-matter `status` from `draft` to `approved` and commit that change yourself (`approve spec: <slug>`).
3. **`/plan`** — `pm` + `engineer` skills together produce a research-grounded implementation plan at `docs/plans/<slug>.md` with repo-specific conventions (cited file:line), per-step type signatures for the tester, and an acceptance-criteria mapping table. Architect runs again if first-of-kind cross-cutting patterns surface. Proposes a commit (`plan: <slug> (draft, N steps)`) before pausing.
4. **Approve the plan.** Before handing off, `/plan` runs the `conformance-reviewer` in fresh context against the spec and plan alone — it checks whether the plan *contradicts* the spec, which is a different question from whether every criterion is covered. Blocking findings are resolved before approval; then flip `status` to `approved` and commit (`approve plan: <slug>`).
5. **`/build`** — Executes one plan step under TDD discipline. The `tester` subagent writes failing tests in fresh context; the `engineer` brings them green; SOLID + Clean Arch checks run per diff; `state.md` is updated; a commit is proposed for the step (`step N: <heading>`). Repeat for each plan step.
6. **`/checkpoint`** (optional, mid-feature) — When something needs amending: `/checkpoint <description>` for a user-described change, `/checkpoint park` to park the feature, or `/checkpoint` with no args for a drift-reconciliation pass. The `documenter` proposes (never silently applies) the amendment; on confirm, applies and proposes a commit.
7. **`/feature-merge`** — Three gates in fixed order: (1) full test suite green, (2) docs reconciliation + acceptance-criteria coverage, (3) `security-reviewer` subagent fresh-context pass. On success: `documenter` authors `docs/summaries/<slug>.md`, updates `docs/domains/<domain>.md` if applicable, marks any superseded parked features, then — depending on your project's merge flow — either proposes the merge mechanics or pushes and opens a pull request whose body is built from the summary. Either way it waits for your explicit confirmation first. In PR flow a *Land the records* step then writes the PR citations, ADR status, and the project state doc on the feature branch (commit `/feature-merge: land records (PR #<n>)`), so the records reach mainline inside the merge. The feature moves to `Phase: in-review` and `state.md` is **not** cleared; the feature is still live.
8. **`/pr-review`** (PR flow only) — When reviewers comment, fetches all three GitHub comment surfaces and classifies each finding per `.claude/references/findings-triage.md`. Accepted in-scope findings are fixed under `engineer` discipline with their own `review:` commits; out-of-scope ones route to `/checkpoint`; findings already answered by the spec or an accepted ADR get a reply citing it. Every reply is proposed as one batch — nothing posts to the PR without your confirmation. Re-run as comments land.
9. **`/feature-merge`** again — once to re-validate the gates against the review fixes, and a final time after the PR merges (possibly by someone else, days later). In PR flow that closeout verifies the records and makes no commit on mainline; the next `/feature-start` or `/fix` clears `state.md` in its own first commit. In local-merge flow, closeout still clears `state.md` and commits on mainline.

The full commit cadence is documented in `CLAUDE.md`'s "Commit cadence" section after install.

If you're arriving from another framework that uses the more common six-phase lifecycle vocabulary, the mapping is:

| Lifecycle phase | devkit command(s) |
|---|---|
| Define | `/feature-start` (brainstorm + spec draft) |
| Plan | `/plan` |
| Build | `/build` (one step per invocation) |
| Verify | `/build` (per-step `tester` invocation + engineer's Verify substep) + `/checkpoint` (on-demand reconciliation) |
| Review | `/feature-merge` Gate 2 (docs reconciliation) + Gate 3 (`security-reviewer` fresh-context pass) + `/pr-review` (human and agent review feedback) |
| Ship | `/feature-merge` Gate 1 (tests green), then the merge proposal or `gh pr create`; closeout once the PR merges |

devkit doesn't rename the commands to match the lifecycle — the command names *are* the workflow vocabulary the pack uses internally. The mapping is here to help orient, not to replace.

## Memory layout

The pack distinguishes **durable** docs (human-readable, live in git, evolve slowly) from a **working pointer** (machine-readable, updated constantly, cleared by the next `/feature-start` or `/fix` in PR flow, by `/feature-merge` in local-merge flow):

```
docs/
  specs/<feature>.md          what we're building (one per feature, lifecycle: draft → approved → merged)
  plans/<feature>.md          how we're building it (one per feature, lifecycle ditto)
  adr/NNNN-<name>.md          irreversible architectural decisions (immutable once accepted)
  summaries/<feature>.md      feature retrospectives (one per merged feature)
  domains/<domain>.md         living domain vocabulary (one per bounded context)

.claude/state.md              active feature, branch, phase, spec/plan paths, parked features
```

Specs answer *what*, plans answer *how*. ADRs are immutable once accepted (supersede with a new ADR if needed). Summaries are written at merge; treated as history within a few days. Domain docs evolve slowly with the project. `state.md` is the working pointer the slash commands read and update.

## Three disciplines worth understanding

These are the patterns that show up everywhere in the pack:

- **Propose before writing.** The `documenter` skill never silently applies a doc edit. The `engineer` skill never silently commits. The `/feature-merge` command never auto-executes the merge. Every durable change is a proposal you confirm; declining is always legitimate. This is the cardinal discipline.
- **Fresh context for adversarial work.** The `tester`, `architect`, and `security-reviewer` all run as subagents in fresh context. This is load-bearing: a tester that absorbed the implementer's rationale produces sympathetic tests; a security-reviewer who sat through the build conversation produces sympathetic findings. Fresh context produces independent eyes.
- **Three-layer doc-currency defense.** The `doc-drift-detector` hook catches drift at the moment of edit. `/checkpoint` (no args) runs an on-demand reconciliation pass. `/feature-merge`'s Gate 2 runs a final-pass reconciliation. All three layers cooperate; none alone is sufficient.

## Uninstall

```bash
rm -rf <target>/.claude
# Optionally: revert CLAUDE.md, .gitignore additions, and docs/{specs,plans,adr,summaries,domains}/
```

The pack does not modify your source code. Removing `.claude/` removes all skills, commands, subagents, hooks, and state. Generated documentation lives in `docs/` and is yours to keep or delete.

## Going deeper

Read the design docs in `docs/design/` if you want the rationale:

- `0001-skill-pack-architecture.md` — the architecture and why this synthesis.
- `comparison-table.md` — why this instead of extending Superpowers, SpecKit, or GSD.
- `walkthrough.md` — what a feature looks like end to end.
- `inventory-and-build-order.md` — the slice-by-slice build plan that produced the pack.

Per-slice validation reports in `docs/validation/` document what was exercised and what surfaced during dogfood.

## Dogfood target

The pack was built incrementally and dogfooded on [Enterprise Agent](https://github.com/example-org/enterprise-agent) (a Google ADK + LiteLLM personal-assistant agent). Slices 1 through 6 were validated by shipping one feature (`notes-write-and-delete`) end-to-end. Later `/feature-merge` closeouts are named in [Status](#status).

## License

The MIT License covers this pack. The terms are in [LICENSE](LICENSE). Copyright Bryan Lorette.
