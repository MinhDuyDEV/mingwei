---
name: mw-adopt-repo
description: Before the first goal, inventory a repository and propose the three adoption files in the Owner's session. Never enroll from a Supervisor or automatically on entry.
---

# Adopting a repository

Ideas from poteto-kit@7d0e290 `ADOPT` (MIT), without its stop after each phase; own wording. All three files define what "green"
means (P7): they are drafts until the Owner approves them.

## 1. Take stock, read only

Run `mw verify-plan` on the intended base before registration. It reads committed names and gates, not results. Inspect the underlying files; record what is unknown:
- The commands that build, test and lint (`package.json` scripts, `Makefile`, `justfile`), and which of them pass
  on the base branch now.
- Types: TypeScript `strict`, `noUncheckedIndexedAccess`; count of `as any`, `@ts-ignore`, `@ts-expect-error`.
- Lint: the config, custom rules, import-boundary rules (module boundaries, dependency-cruiser), dead code and
  dead export tools. Count suppressions: `rg -c 'eslint-disable|oxlint-disable|biome-ignore|# noqa|# type: ignore'`.
- CI workflows and git hooks; which checks they run.
- Use skill `mw-verify` to review the runner, setup, serving build, isolated data, case counts, controls and cleanup.
  If a reusable guide is missing, `mw verify-plan --draft verify` prints a proposal. Record gaps under Not enforced.
- Check models, property tests, snapshots and allowlists. Use skill `mw-formal-verify` for an existing proof or a
  high-risk transition property. Consider `mw verify-plan --draft formal` only if justified. Reuse existing guides;
  present optional drafts separately. No installs, automatic gates or product writes during discovery.

## 2. Draft `.mingwei.json`

From `~/.mingwei/kit/templates/repo/mingwei.json.example`:
- `repo_id`: unique on this machine (two repositories with the same folder name must differ).
- `base`: the branch goals start from and land on.
- `gate.quick` (seconds to a few minutes, run on every handback) and `gate.full` (the whole suite, once per merge
  batch): commands that exist and pass on the base today. Nothing narrower than what CI runs. `mw` runs a gate
  as one command without a shell: write a chain as `sh -c 'a && b'`.
- `max_stacks`: 3, lower when RAM is short.
- `protected`: path globs per brake (P1 migrations and schema, P2 auth, P3 public API, P7 CI, lint config,
  `.mingwei.json`, `paseo.json`, `AGENTS.md`).
- `rebuildable_ignored`, `allowlists`.

## 3. Draft `paseo.json`

From `templates/repo/paseo.json.example`: `setup` that installs dependencies, `teardown` ending in `|| true`,
`servicePorts` within the range the repository allows, a `service` script per app that reads `$PASEO_PORT`, and
the gate scripts. Teardown with `down -v` only for data that rebuilds.

## 4. Draft the AGENTS.md block

From `templates/repo/AGENTS.md.snippet`, at most 300 words, appended, never overwriting: Gate, Verification,
Repository brakes (path → brake), Banned patterns (what, why, instead, which check catches it), Not enforced (the
stock-taking above: rules nothing checks yet), Stack.

## 5. Ask, then commit

- Show the Owner the three diffs, optional guides and inventory in one decision-needed. Name the checks that are missing and
  what adding each would cost; adding or turning on a check is the Owner's call (P7).
- With explicit approval, commit only approved files on the base branch. `paseo.json` takes effect for new
  worktrees. Run `mw doctor` and `mw verify --gate quick` in the main checkout.
- Write `trust level: 0` and the date at the top of `~/.mingwei/repos/<repo_id>/grants.md`. The repository starts at
  level 0 whatever level other repositories reached.
