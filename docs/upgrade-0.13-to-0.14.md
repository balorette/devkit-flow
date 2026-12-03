# Upgrade from 0.13 to 0.14

Use this page when `.claude/.devkit-version` is `0.13.0` or `0.13.1`.

Run the commands in a clone of this repository. On Windows, use Git Bash. Pass the project path to `install.sh`.

## 1. Select the tag

`v0.14.0` is the 0.14.0 release. When tag `v0.14.1` exists, use `v0.14.1` in the checkout command below.

```bash
git fetch --tags
git checkout v0.14.0
```

`git checkout` of a tag leaves the clone in detached HEAD. That is expected. Run `install.sh` from that checkout.

Do not run `git pull` on `main` for this upgrade. A tag is the pin for this release.

## 2. Dry-run

```bash
./install.sh /path/to/your-project --dry-run
```

Read the plan summary.

- `update` means the installer will replace that pack file.
- `new` means the installer will add that pack file. 0.14.0 adds `.claude/skills/ste-writing/SKILL.md`, `.claude/references/writing-style.md`, and `.claude/references/agent-report.md`.
- `skip` means the project copy differs from the last install. The installer will leave that file. A skip also hides a pack update of that same file. See [Skipped files](#4-skipped-files).
- A `CLAUDE.md.template changed` warning means your `CLAUDE.md` needs the paragraph in the next section. The installer does not write `CLAUDE.md` on an update.

A 0.13 install that did not edit pack files shows no `skip` line. When a `skip` line is present, decide about that file before the real install.

## 3. Install, then edit CLAUDE.md

```bash
./install.sh /path/to/your-project
```

The installer asks `Proceed with update? [y/N]`. Answer `y`. Enter alone aborts the run and writes nothing.

The installer does not edit `CLAUDE.md` or `.claude/state.md`.

After the install, open `.claude/MIGRATIONS.md` in the project. Apply each section newer than the version you had. For a 0.13.0 or 0.13.1 install, that section is `## 0.14.0`.

Add this paragraph to `CLAUDE.md`, in `## How to read this project`:

```
When you write agent instructions, plans, specs, PR bodies, or agent reports, follow `.claude/references/writing-style.md`. Do not use that style for chat replies or for operator UI copy.
```

When the 0.13 section is still in its install order, the `devkit pack` blockquote is one line. A blank line follows it. The next text line is `Two sources of truth, addressed differently:`. Insert the paragraph between that blank line and that text line. Leave one blank line after the new paragraph.

When that text line is absent, place the paragraph after the blockquote. Leave every other line in the section alone.

`.claude/state.md` did not change in 0.14.0. Leave it alone.

The installer then tells you to merge the template diff into `CLAUDE.md`. The plan also offers `/claude-md-merge`, or a diff against `pack/CLAUDE.md.template`. Do not replace `CLAUDE.md` with that template. The template still has slots such as `{{PROJECT_NAME}}`. The 0.14.0 edit is the paragraph above.

When the tag was `v0.14.0`, this command prints `0.14.0`:

```bash
cat /path/to/your-project/.claude/.devkit-version
```

When the tag was `v0.14.1`, the same file prints `0.14.1`.

## 4. Skipped files

When you intend to overwrite every file in the skip list, use `--force`. That is the only case for `--force`.

`--force` does not take a file path. It overwrites every skipped file. The installer copies each old file, then writes the pack file. It prints the backup path. That path is under `.claude/.devkit-bak/.claude/` and ends with a UTC timestamp.

When you need to keep one skipped file, do not use `--force`. Copy the one pack file you want into the project. Run the dry-run again.

For a path under `.claude/skills/`, `.claude/agents/`, `.claude/commands/`, `.claude/hooks/`, or `.claude/references/`, the pack copy is `pack/` plus the path after `.claude/`.

```bash
cp pack/skills/engineer/SKILL.md /path/to/your-project/.claude/skills/engineer/SKILL.md
```

`.claude/devkit-orientation.md` comes from `pack/devkit-orientation.md`. `.claude/MIGRATIONS.md` comes from `pack/MIGRATIONS.md`.

When the file matches the pack, the next dry-run lists it as `unchanged`. When the dry-run no longer lists that file under `skip`, run the install without `--force`. The skip you kept stays in the project.

When you intend to replace every skipped file, run:

```bash
./install.sh /path/to/your-project --dry-run --force
./install.sh /path/to/your-project --force
```

Answer `y` at the prompt. Read the backup path the installer prints for each file.

Do not edit a pack-tracked file to repair it. An edit makes the next `install.sh` report `SKIP`. Later pack updates then do not reach that file.

A 0.13.0 copy of `.claude/skills/engineer/SKILL.md` may still say "Verify substep 5" after that step moved. The pack copy has the fix. When you did not edit that file, this install replaces it.

## 5. A project writing-style file

Keep the project file. One example path is `docs/ai/writing-style.md`. It holds the project rules. Those rules are the glossary path and the local exceptions.

The pack file `.claude/references/writing-style.md` is the pack standard. `pm` and `documenter` load that path.

Do not edit `.claude/references/writing-style.md`. Do not paste project rules into it. An edit makes a later `install.sh` report `SKIP` for that file. The project then does not receive pack updates for it.

The installer does not read or write the project file. The two paths are different. Do not delete the project file.

Leave the new `CLAUDE.md` paragraph as written. It names the pack file. When `CLAUDE.md` already names the project file, leave that pointer in place.

## 6. Commit

`/feature-start` requires a clean git tree. The installer prints the `git add` line and the `git commit` line. Apply the `CLAUDE.md` paragraph before you commit the install. When that commit already exists, commit the paragraph in a second commit.
