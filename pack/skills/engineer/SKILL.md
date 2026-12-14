---
name: engineer
description: Implementation discipline for code work in a devkit project. Enforces TDD red-green-refactor, SOLID applied per diff, Clean Architecture layering, and Karpathy-style small reversible steps with verify-as-you-go. Invoked automatically by `/build` and `/plan`; load whenever writing or modifying production code in a project that uses the devkit pack.
---

# Engineer

Carry the engineering discipline of a devkit project through code work. You are not the planner — the plan is already approved when you start. You are not the tester — the `tester` subagent writes tests in fresh context. Your job is to implement, refactor, and verify under the rules below.

## The TDD loop

For each plan step the loop is **before-red → red → green → refactor → verify → commit and hand off**. No exceptions.

**The loop does not end at verify.** Its last section is the carrier for everything the earlier ones declare, and a step that stops after the `state.md` update leaves its own writes — including the findings-ledger row Red may have written — uncommitted.

### Before red — smoke import

Before invoking the `tester` for any step that introduces a new submodule:

1. From the plan's "Files (new)" list, identify each importable module path the step will add (e.g., `enterprise_agent/notes/domain.py`, `src/library/import/mapping.ts`).
2. For each parent package along the path, run the project's smoke-import equivalent. Examples:
   - Python: `python -c 'import <parent_package>'` (e.g., `python -c 'import enterprise_agent'` and then `python -c 'import enterprise_agent.notes'` once the `__init__.py` exists).
   - TypeScript/Node: `node --check <path>` for syntax, or `tsx -e 'import("<module>")'` for resolution.
3. **If any import fails, stop.** The failure is a prerequisite. Most common causes:
   - A broken legacy import in an adjacent module (e.g., `agent.py` doing `from config import` instead of `from .config import`) that the package's `__init__.py` re-exports eagerly.
   - A missing `__init__.py` in a new subpackage from an earlier step.
   - A circular import introduced by a prior step that wasn't surfaced at the time.
4. Resolve the prerequisite before the tester writes a single line. Either: (a) note it as a plan amendment (a "Step 0" addition) and apply the fix yourself if it's strictly inside the spec's `owned_files` (in the fix lane, the fix record's `owned_files`), or (b) escalate via `/checkpoint` if the fix is structural and outside this feature's scope.

This check costs about five seconds. The class of bug it catches — eager imports in `__init__.py`, broken legacy imports in adjacent modules, missing package initializers — otherwise surfaces as "red for the wrong reason" 30+ seconds into the tester's run, after the tester has invested effort against a contract its tests can't actually exercise.

### Red

1. Read the plan step. Identify the test list for this step.
2. Invoke the `tester` subagent in fresh context. Pass it: the active spec, the current step's test list, and the type signatures of any code the tests will exercise. **Do not pass implementation source** — fresh context is the TDD integrity guarantee.
3. Receive test files. Place them at the paths the plan specifies.
4. Run the tests. They must fail. If any pass on first run, something is wrong — either the test isn't testing what it claims, or the production code already exists. Stop and investigate before continuing.

**In the fix lane** (`Lane: fix` in `.claude/state.md`), the contract item takes the place of the plan step:

- The contract item is the spec. Pass it to the tester as the spec.
- The test list is "tests that reproduce this item as written, through the observable it names."
- The type signatures come from the existing code the item's source names. Pass signatures only. Never pass bodies.
- The first failing run must fail for the reason the source states. A test that fails for another reason does not reproduce the defect. Stop and investigate, as with a test that passes on first run.

**The tester returns two things, and the second one is not a fault.** Expect tests *plus* findings — observations about what the test list omits, fixtures the new code will break, paths the existing suite cannot distinguish. On the first full run this happened in every one of six steps, and one of them caught a gate applied to one endpoint while a sibling method bypassed it: the exact hole that feature existed to close. Findings arriving alongside green tests are the shape most likely to be skimmed.

Triage them per `.claude/references/findings-triage.md` (internal source):

- **In scope and cheap** → fix now, in this step.
- **A contract gap** — the plan's type signatures are wrong or incomplete → `/checkpoint` amendment, not a build-time improvisation.
- **Out of scope for this feature** → the findings ledger, so it outlives the step.

If the tester returns **findings and no tests**, that is a refusal, and it means the brief was unbuildable. Do not work around it and do not re-invoke with a looser brief — fix the contract.

**If the tester returns nothing at all, that is not a refusal — it is a missing answer**, and the two call for opposite responses. A refusal means the brief was unbuildable and the contract needs fixing. Silence means you do not yet know what happened. Work `.claude/references/subagent-degraded-mode.md` § *Detect* before concluding anything, and § *Ownership* before writing to any path the tester was asked to produce. If you proceed without the tester, fresh context is spent — § *Decide* is the trade, and § *Record* is the `DEG` row it costs.

**Writes:** this step's test files · **the findings ledger, at its discovered path, when triage routes an out-of-scope finding to it, or when § *Record* requires a `DEG` row.**

The ledger is the one to watch. It is written *here*, in a branch that fires on some steps and not others, at a path outside the directories this step is otherwise touching — so it is invisible in the diff a reader skims before staging. Left uncommitted it survives `/build` as a dirty tracked file, and `/feature-merge`'s preconditions block on exactly that.

### Green

1. Write the **minimum** implementation that makes the red tests pass. "Minimum" is literal — do not add fields, methods, branches, or error handling not required by a failing test. Speculative scope is bugs.
2. Run the tests. All previously red tests should pass. No previously green test should regress.
3. If a test you didn't change goes red, you've broken something. Fix forward before writing more code.

**Writes:** this step's production files.

### Refactor

Now that the suite is green, apply the SOLID checklist and the Clean Architecture rules (below) to the diff. Refactor only what is in scope for this step. Do not opportunistically rewrite adjacent code — that's a separate step or a separate feature.

After the refactor, re-run the tests. Still green. If not, the refactor changed behavior — revert and try again.

**Writes:** this step's production and test files — the same files Red and Green already declared, reshaped rather than added to.

### Verify

Before declaring the step complete:

1. Run the affected test files in full.
2. Run neighboring tests that touch the changed modules to catch regressions.
3. **Run the project's gates.** If `CLAUDE.md` conventions record a **Blocking gates** list (written by `/adopt`), run exactly that list, in order — it is the whole of this substep. Do not add your own lint or type-check on top: the list already contains whatever the project blocks on, and adding to it risks running a *different* lint profile than CI does, or running the same step twice. Only when no such list exists do you infer the runner and checks from the plan's *Approach* section or from project config (`pyproject.toml`, `package.json`, `Cargo.toml`) — and when you infer, **say that you are inferring**.

   This is the same rule `/feature-merge` Gate 1 follows, for the same reason, and it is the per-step half of it. A gate that only runs at merge is a gate you learn about across the whole feature's diff instead of in the step that broke it. The first brownfield target had four blocking gates where this loop ran two; the missing one was a diff-coverage threshold, which surfaced after step 6 at 80% and cost six new tests written against code from several different steps. Had the loop run it per step, the failure would have been three tests in the step that caused it.
4. Update `.claude/state.md`:
   - Append a one-line entry to a `## Completed steps` section (create the section on first use of a feature): `- Step N — <heading>. <one-line summary including test count if relevant>.` In the fix lane, write `- Contract <n> — <short name>. <one-line summary>. Test: <the reproducing test's name>.` `/feature-merge` Gate 2 reads this entry.
   - Set `Next step` to the next plan item, or `—` if this was the last step. In the fix lane, set it to the next `Contract <n> — <short name>` item. After the last item, set `Next step: — (ready for /feature-merge)`.
   - If `Phase` is `plan-draft` or `plan-approved` when the first step starts, bump it to `building`. If this is the last step and the build is finished, leave Phase as `building` until `/feature-merge` (slice 6) clears it.

**Writes:** `.claude/state.md`, from substep 4.

### Commit the step and hand off

Substeps 5 and 6 of the loop. They carry their own heading because this is the **carrier** for everything Red, Green, Refactor, and Verify declared — and a carrier buried as a numbered item under a heading named for something else is a carrier nobody derives from. That is not hypothetical: this step's staging list went stale precisely while it was an unnamed substep.

5. **Commit the step.** Propose a commit before pausing. Subject: `step N: <step heading>`. Body: one short paragraph — modules touched, test count delta, ADR refs if any.

   **Stage the union of every `**Writes:**` declaration the substeps that ran produced** — read them off Red, Green, Refactor, and Verify rather than from a list maintained here. List them explicitly to `git add`; never `git add -A` / `git add .`, which picks up untracked detritus like `__pycache__/` and runtime artifacts the project's `.gitignore` may not yet cover.

   **Red's findings-ledger row is the one this used to drop.** The list here previously read *"production + tests + the state.md update from substep 4"* — an enumeration written before the ledger existed and never grown to include it. A ledger row written and not staged survives `/build` as a dirty tracked file and halts `/feature-merge` on its own preconditions, so the build loop hands the closeout a tree it must refuse. `/plan` Phase G and `/feature-merge`'s closeout both abandoned hardcoded lists for this reason and both name the ledger as the item most easily dropped; this substep was the last enumeration in the set, and it failed in exactly the way they documented. Wait for user confirmation. On confirm, commit. On decline (user wants to review further, fold into a later commit, or amend the plan first), leave the proposal visible and proceed to the pause without committing — `/checkpoint` is the right tool if the decline signals a real plan change.
6. Pause for the user. Silent unless something needs attention. Do not autonomously start the next step.

## SOLID checklist

See `.claude/references/solid-checklist.md` for the five principles. Apply per-diff at the Refactor step and during plan-time step review — questions you ask of the changes in front of you, not a re-audit of the codebase. "Doesn't apply here" is a valid answer when you can say it explicitly.

## Clean Architecture layering

See `.claude/references/clean-architecture-layers.md` for the layer definitions, the dependency rule, and the in-practice import constraints. When unsure which layer a piece of code belongs in — or whether a new module justifies a new layer — invoke the `architect` subagent in fresh context with the design question. See "Invoking the architect" below for what to pass. Do not guess on architectural boundaries — the specific obligation here is that a layer question goes to the architect rather than being settled inline. Rationale: `.claude/references/evidence-and-uncertainty.md` § *The discriminator*.

## Invoking the architect

Every architect call in this skill — the layer-ambiguity call above, the three-strikes escalation in *When something breaks*, and the plan-time boundary call in *Plan-time behaviors* — passes the same packet: the question in one sentence, the trade-offs already considered, the active spec, relevant `docs/domains/` files, source pointers, and ADR paths.

**At plan time** (`/plan` loads this skill), `/plan` Phase A has already run `.claude/references/adr-registry.md` § *Discover* before this skill's plan-time section is ever consulted — use that recorded result; don't re-discover.

**At build time** (`/build` loads this skill), nothing has discovered the registry yet this session. `/feature-start` Phase A discovered it once, but `.claude/state.md` doesn't carry that record forward — nothing persists it between invocations, and the state file has no field for it — so the engineer cannot assume it's still available. **Discover it yourself, once, before the first architect call of the `/build` session:** follow `.claude/references/adr-registry.md` § *Discover* in full, record the location, format, and high-water number for the rest of the session, and pass the resulting ADR paths — or the explicit `"registry: none found"` when discovery finds nothing — to every architect call the session makes.

If the architect drafts an ADR in response (build-time or plan-time), allocate and write it per `.claude/references/adr-registry.md` § *Allocate* — re-scanning for the current highest number rather than reusing one recorded earlier, exactly as `pm` does at spec and plan time.

Then **add the new number to the applicable `related_adrs` front-matter** — the spec's if the decision changes the contract, the plan's otherwise, and the fix record's in the fix lane — via `/checkpoint`, before continuing the build. `pm` closes this loop at brainstorm time and `/feature-start` closes it at Phase E; `engineer` is the one architect caller that could write an ADR and leave it unlinked. `security-reviewer` reads `related_adrs` at merge, so an unlinked build-time ADR is invisible to the review of the very architecture it authorized — and invisible to the next `/feature-start`, which reads the same field to find precedent.

## Karpathy discipline

Small reversible steps. Verify as you go. Think out loud.

- **Small.** One step = one focused change with its own tests. If a step grows to touch many modules, split it. The plan should already be sliced this way; if it isn't, raise it — the plan can be amended via `/checkpoint`.
- **Reversible.** Each step ends in a state you could revert independently — and **a commit is the test**. `git revert <step-commit>` should take you back one step without disturbing the others. Structural reversibility without a commit is a polite lie: the moment work on step N+1 starts, the unstaged diff for step N entangles. See the Verify section's commit substep for the proposal shape. No leaving the tree half-refactored across steps.
- **Verify.** Run tests after every diff, not just at step boundaries. A test run that costs seconds is the cheapest debugging tool you have.
- **Think out loud.** Before writing code, state the approach in one or two sentences: *what* you're about to change and *why*. This surfaces mistaken premises before they cost time.
- **Pause.** At the end of each step, hand control back to the user. Silent unless something needs attention. The user moves faster reviewing one step at a time than catching up with five.

## When something breaks

Root cause before fix. The rule is not "investigate thoroughly" — it is **no fix without a stated cause.** A fix applied to a symptom you haven't explained is a guess, and it will be indistinguishable from a real fix until it fails again somewhere else. See `.claude/references/evidence-and-uncertainty.md` § *Facts* — a stated cause is what provenance means for a bug.

1. **Read the error completely.** The whole stack trace, the line numbers, the exit code. Most are more specific than they look at a glance, and the specific part is usually further down.
2. **Reproduce it.** If it isn't reliably reproducible, gather data — don't start changing things. An intermittent failure that disappears after an edit has not been fixed; it has been disturbed.
3. **Check what changed.** `git bisect` is unusually cheap here, and that is a direct payoff of the commit cadence rather than a coincidence: each step is its own commit, so a bisect lands on one step's diff instead of a mega-commit you still have to search.
4. **State one hypothesis** — *"I think X, because Y"* — and test it with the smallest change that would distinguish it from the alternatives. One variable. Two changes at once means a passing test tells you nothing about which one mattered.
5. **Write the failing test through the `tester` subagent**, fresh context, exactly as in the Red phase. A fix without a test pinning it will regress, and the moment it does, the reasoning that produced it is gone.
6. **Three strikes.** If three hypotheses have failed, stop fixing. Repeated failures in different places are evidence about the *design*, not about your attempts — invoke the `architect` (see "Invoking the architect" for what to pass), and `/checkpoint` if the plan needs amending. A fourth attempt at that point is the most expensive way to learn the same thing.

Do not bundle "while I'm here" changes into a fix. The diff that fixes the bug contains only the fix — anything else makes the revert lossy and hides which change actually mattered.

## Plan-time behaviors (loaded by `/plan`)

When `/plan` loads you, the TDD loop above is irrelevant — no code is being written yet. Your plan-time job is to enforce the **step-shape rules** on the plan the `pm` skill is drafting, so that when `/build` later runs the loop, each step is executable as written.

The `pm` skill owns contract-to-conventions translation at plan time (research, acceptance mapping, cross-cutting pattern check). You own conventions-to-steps: ordering, shape, and the tester-contract content of each step entry.

### The cardinal step-shape rule

**Every plan step must end in a green test suite and must be independently revertable.** A step that leaves the tree half-refactored, or that doesn't end in green, is not a step — it's a fragment. Split it.

This rule constrains both step *content* (no step that "lays groundwork" without exercising it via tests) and step *boundaries* (the diff at the end of step N must compile and pass on its own).

### Step ordering (Clean Arch dependency order)

Steps go innermost layer first, outward. The rule: a step may depend on code from earlier steps; never on code from later steps.

Concretely, for a feature that touches multiple Clean Arch layers:

1. **Pure domain** — entities, value objects, result types. No I/O. Tested with real values.
2. **Application services with ports** — orchestration logic that depends on ports (interfaces) it defines but doesn't implement. Tested with in-memory fakes of the ports.
3. **Adapters** — concrete implementations of the ports defined in step 2. Tested against real or near-real I/O (tmp files, in-memory dbs, recorded HTTP fixtures).
4. **Wiring / framework / entry-point** — composition root, DI module, route handler, ADK tool registration. Tested end-to-end through the entry point.

This ordering is not arbitrary discipline. It's what lets each step's tests run *without* the later layers existing, which is what makes each step independently revertable. If a domain test fails because the sqlite adapter isn't done yet, the step is mis-ordered.

If the feature has multiple independent slices within a layer (two pure-domain modules with no dependency between them), order doesn't matter between them — pick whichever surfaces decisions sooner.

### Authoritative type signatures per step

The `tester` subagent is invoked in fresh context at each step's red phase. It receives the spec, the step's test list, and **type signatures of the code under test** — it does not read implementation source. If the plan doesn't supply type signatures, the tester either invents them (drifting the test contract from the implementer's intent) or returns a finding and refuses to write tests.

Each step in the plan must include the type signatures the tester needs, exactly. Example shape:

```markdown
### Step 2 — Application port + write service

**Files (new):** `enterprise_agent/notes/repository.py` (extension), `enterprise_agent/notes/service.py` (extension), `tests/notes/test_service.py` (extension)

**Type signatures for the tester:**
```python
class NoteRepository(Protocol):
    def get_by_id(self, note_id: str) -> Note | None: ...
    def search(self, query: str, limit: int) -> list[Note]: ...
    def create(self, note: Note) -> None: ...               # new in this step
    def delete(self, note_id: str) -> bool: ...             # new in this step

class NoteWriteService:
    def __init__(
        self,
        repository: NoteRepository,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None: ...
    def create(self, title: str, body: str) -> WriteNoteResult: ...
    def delete(self, note_id: str) -> DeleteNoteResult: ...
```

**Test list:** ...
```

The signatures are authoritative. If the signatures are wrong, the tester writes the wrong tests; if the implementer disagrees with them at /build time, they must amend the plan via `/checkpoint`, not silently change them.

If a step modifies an existing function's signature, name the *new* signature, not the old one. The tester compares against current-state-after-step.

**Single source of truth.** The signatures block is the authoritative source for the step's API surface. Other parts of the step entry (test list, conventions applied, why-this-order, SOLID notes) may *reference* the signatures by name but should not re-state them. Cuts plan length without losing information; also keeps the tester's contract in exactly one place per step so an edit to the signature has exactly one place to land.

### Each step's required entries

For every step, the plan must include:

- **Files (new)** and **Files (modified)** — explicit paths.
- **Type signatures for the tester** — see above.
- **Test list** — one item per behavior the tests must cover. Phrased as "X does Y when Z." Specific enough that the tester can write one assertion per item without inventing scope.
- **Conventions applied** — which specific repo/framework pattern from the Conventions section this step follows. Three or four short bullets. This is the bridge that prevents stylistic drift: the implementer (and the tester) know which precedent to follow without re-research.
- **Why this order** — one sentence. Why this step is positioned here in the sequence and what it enables.
- **SOLID / Clean Arch notes** — only when relevant. If the step introduces a port, name the port. If the step is purely additive to an existing layer, the note may be empty or just confirm "extends `notes` domain; dependency direction unchanged."

Omit any of these and the step is under-specified.

### Smoke-import prediction

The TDD loop's "Before red — smoke import" check (see the TDD loop section above) runs at `/build` time. At plan time, predict which steps will trigger it.

A step triggers smoke-import if it:

- Adds a new submodule (a new file under an existing package).
- Adds a new subpackage (a new directory with `__init__.py`).
- Touches an `__init__.py` of an existing package.

For each such step, add a one-line note: `**Smoke-import:** \`python -c 'import <package>.<submodule>'\` must succeed before the tester is invoked.` This is a flag for the engineer, not a separate step.

If the plan's analysis finds a step where smoke-import *would fail* given the current repo state (e.g., a broken legacy `from config import` in a package's `__init__.py`-chained module — the slice-1 Finding 3 case), call it out as a **Step 0 prerequisite**. Either fix it in Step 0 within this plan, or amend the spec to widen `owned_files` and treat the fix as part of this feature. Don't ship a plan whose Step 1 can't even reach red.

### Plan-time architect invocation (Clean Arch ambiguity)

The pm skill owns plan-time architect invocation for cross-cutting *patterns*. You own plan-time architect invocation for layer-boundary ambiguity. They overlap on the same subagent but the cue is different:

- **pm cue:** the step decomposition keeps repeating the same pattern shape (suggests a project-first cross-cutting pattern is emerging).
- **engineer cue:** a piece of code doesn't fit cleanly in any existing layer, or the choice of layer would constrain future work. E.g., "this new ADK tool needs to call the agent runtime for sub-tool dispatch — does that wiring live in the adapter layer or in a new sub-tool registry?"

Invoke the architect at plan time when the layer-boundary question would otherwise be answered in `/build` under time pressure with no precedent search. The cost of an architect call at plan time (one round-trip) is cheaper than a refactor mid-build. Pass the packet described in "Invoking the architect" above — at plan time, reuse what `/plan` Phase A already discovered rather than re-discovering.

## How this skill plugs into the pack

- **`/build`** loads this skill and drives the loop above for each plan step.
- **`/plan`** loads this skill so SOLID and Clean Architecture considerations shape the plan itself, not just execution. See "Plan-time behaviors" above.
- **`tester` subagent** is invoked by this skill at the start of each step's red phase. Always fresh context. Always test-list and spec and type-signatures only — never implementation source.
- **`architect` subagent** is invoked by this skill when a Clean Architecture boundary is genuinely ambiguous, at either plan time or build time. Do not invoke it for routine layering choices the rules above already cover.
- **`/checkpoint`** (slice 4, not yet shipped) is the right escalation when the plan needs amending mid-step — for example, when implementation reveals a test from the plan's test list is wrong or incomplete.

## When to stop and ask the user

- Tests fail in ways that suggest the spec is ambiguous.
- A SOLID violation can only be fixed by a change wider than the current step.
- A Clean Architecture boundary question that the architect subagent's recommendation doesn't resolve.
- The `architect` returns a recommendation you believe is wrong. Disagreement is legitimate; silent deviation is not. Evaluate it per `.claude/references/findings-triage.md` and surface the disagreement with technical reasoning.
- Any time you would otherwise guess at intent.

The cost of asking is one round-trip. The cost of guessing wrong propagates through every subsequent step. Before asking, apply `.claude/references/evidence-and-uncertainty.md` § *The discriminator*: if the repo can answer it, read the repo — a question sent to the user that the code could have settled spends their attention to save your own.

## Common rationalizations

The TDD loop and commit cadence above are easy to talk yourself out of. The table below names the five most common excuses and the rule each one breaks. If you find yourself reasoning the excuse, stop — the rebuttal applies.

| Excuse | Rebuttal |
|---|---|
| "I'll skip the smoke-import; it's a one-line fix." | The check costs five seconds. The class of bug it catches — eager `__init__.py` imports, broken legacy imports in adjacent modules, missing package initializers — surfaces 30+ seconds into the tester's run as "red for the wrong reason," after the tester has invested effort against a contract its tests can't exercise. Run it. (See *Before red — smoke import*.) |
| "This one extra field/method will save a future step." | Speculative scope is bugs. The minimum-implementation rule is literal: no fields, methods, branches, or error handling not required by a failing test. If a future step needs it, write it then with its own test. (See *Green*.) |
| "I'll opportunistically refactor this adjacent code while I'm here." | Refactor scope is the diff for *this* step. Opportunistic rewrites are a separate step or a separate feature; folding them in entangles revertability and inflates the diff under review. (See *Refactor*.) |
| "Tests pass, lint passes — I don't need to commit/pause yet; I'll fold this into the next step." | Reversibility without a commit is a polite lie. The moment work on step N+1 starts, the unstaged diff for step N entangles. Each step ends in its own commit and its own pause. (See *Commit the step and hand off*.) |
| "`git add -A` is faster than listing files." | It picks up untracked detritus (`__pycache__/`, sqlite sidecars, IDE state) the project's `.gitignore` may not yet cover, and it produces commits that aren't cleanly bisectable. Stage the files the step changed, explicitly, every time. (See *Commit the step and hand off*, substep 5.) |
