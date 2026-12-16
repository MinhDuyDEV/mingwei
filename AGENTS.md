# mingwei kit

This folder is the mingwei kit: the rules, templates, checks and installer for a team of agents on Paseo. The design
is `docs/system-design.md` (Vietnamese); section numbers below point into it.

## If you are a Director or a Director's Scout

You sit in the kit's workspace because the Director has no product repository of its own (§5.1). That gives you no
authority over the kit:
- Do not edit any file in this folder (P7: the rules define what "green" means). `mw-guard` blocks `edit` and
  `write` here for assigner roles. Propose a change in your report instead.
- Your state lives in `~/.mingwei/director/` (goals, journal, `accepts.jsonl`), not here.
- Product repositories are found with `mw status --all`; their files are in `~/.mingwei/repos/<repo_id>/`.

The rest of this file is for whoever changes the kit.

## Layout

- `contract/COMMON.md`, `contract/turn-end.md`, `roles/<role>.md`: the prompt of each role. `./install` builds
  `build/<role>.md` = COMMON + role + turn-end and hangs it on provider `mw-<role>`. `build/` is not committed.
- `contract/enforcement.md`: rule → what makes it hold. Never part of a prompt.
- `templates/`: goal, brief, handback and the rest; `templates/repo/`: what a product repository gets.
- `skills/mw-*/SKILL.md`: user-level skills, linked into `~/.agents/skills`.
- `extensions/mw-guard.ts` and `mw-guard.rules.json`: the pi extension that blocks commands and Paseo tools by role.
- `tools/mw`: the CLI (Python 3.9+, standard library only).
- `paseo/`: providers, profiles, the resume prompt, tested versions, and `lab/` for a lab daemon.
- `eval/`: scenarios run against a lab daemon, graded from git and files.

## Checks before a commit

```bash
python3 -m unittest discover -s tests          # mw, the installer, the kit's invariants
node --test tests/guard.test.mjs               # mw-guard (node 22.18+ runs the .ts file directly)
./install plan                                 # what apply would change on this machine
```

Run them with `/usr/bin/python3` too: the floor is Python 3.9. A new `mw` check starts with a fixture that fails
before the code exists (§17.1). Paseo behaviour in tests comes from events captured on a real daemon
(`tests/fixtures/paseo-<version>/`, captured with `MW_GUARD_CAPTURE` in the lab), never from memory.

## Rules for prompt files

- Word ceilings (§12.2, `wc -w`) only go down; the kit test reads the table in the design. Over the ceiling: drop a
  sentence before you add one.
- Prompts are English; reports to the Owner are Vietnamese.
- A prompt names only tools, `mw` commands and skills that exist in the slice that installs it (§12.1 rule 9). The
  kit test fails on a ghost.
- A new rule gets a row in `contract/enforcement.md` in the same change: what enforces it, or the eval that grades
  it, or `GAP`. The number of `GAP` rows stays under `gap_ceiling`.
- `turn-end.md` is always last in a build; nothing comes after it.

## Sources

- A file copied from an MIT or Apache source starts with `Adapted from <repo>@<commit> <path> (<license>)` and
  is listed in `NOTICE.md`. Files in `contract/` and `roles/` are listed only in `NOTICE.md`: a first line would
  leak into the system prompt.
- Never copy wording from epistex or alliance-work (no license). Ideas only, own wording; `NOTICE.md` records the
  eight-word check.
- Pinned commits of every source are in `docs/research/README.md`.

## Changing Paseo-facing behaviour

- Touch Paseo only through public MCP tools and documented config keys. The eval runner alone may also use the
  official public Paseo SDK against an isolated lab daemon, never the main daemon. Agent orchestration inside
  Paseo remains MCP-only.
- A Paseo upgrade: run the checks of §19.6 in a lab daemon (`paseo/lab/`), never on the main daemon, then update
  `paseo/tested-versions.json`.
- The installer is the only writer of `~/.paseo/config.json` for the kit. It backs up first, keeps the Owner's
  edits to a profile, and `./install rollback` undoes the newest apply.
