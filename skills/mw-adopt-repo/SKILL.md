---
name: mw-adopt-repo
description: Use when a repository joins mingwei - before its first goal - to take stock of its checks with read-only commands and to draft its .mingwei.json, paseo.json and AGENTS.md block for the Owner to approve. A Supervisor writes no repository files, so give the drafting to a Lead lane or do it in the Owner's own session.
---

# Adopting a repository

Ideas from poteto-kit@7d0e290 `ADOPT` (MIT), without its stop after each phase; own wording. All three files define what "green"
means (P7): they are drafts until the Owner approves them.

## 1. Take stock, read only

Run only commands that change nothing, and write down what each showed:
- The commands that build, test and lint (`package.json` scripts, `Makefile`, `justfile`), and which of them pass
  on the base branch now.
- Types: TypeScript `strict`, `noUncheckedIndexedAccess`; count of `as any`, `@ts-ignore`, `@ts-expect-error`.
- Lint: the config, custom rules, import-boundary rules (module boundaries, dependency-cruiser), dead code and
  dead export tools. Count suppressions: `rg -c 'eslint-disable|oxlint-disable|biome-ignore|# noqa|# type: ignore'`.
- CI workflows and git hooks; which checks they run.
- Find the repository's user-journey runner (e2e, Playwright or scripts). Record its clean start, seed, isolated
  ports and data, how to check the running build SHA, and cleanup limited to that stack. Propose controls for a
  known defect, a correct build and missing dependencies. Look for per-case input, expected and actual results,
  counts and skips. A zero-case run or wrong build proves nothing; record gaps under Not enforced.
- Formal models or property tests; snapshot or golden files; allowlist files a check skips over.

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

- Show the Owner the three diffs and the stock-taking in one decision-needed. Name the checks that are missing and
  what adding each would cost; adding or turning on a check is the Owner's call (P7).
- With the Owner's yes, commit the three files on the base branch, then `paseo.json` takes effect for new
  worktrees. Run `mw doctor` and `mw verify --gate quick` in the main checkout.
- Write `trust level: 0` and the date at the top of `~/.mingwei/repos/<repo_id>/grants.md`. The repository starts at
  level 0 whatever level other repositories reached.
