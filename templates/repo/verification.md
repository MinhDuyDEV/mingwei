# Verification guide — draft for Owner review

<inventory>

## Observable outcome

- Caller, action, fixed input and expected result:
- Persistent effects and forbidden extra writes:
- Entry point and source of the expectation:

## Reproduction in a clean checkout

- Prerequisites, pinned versions, isolated ports, resources and seed:
- Check actual serving build and environment; stop if wrong:
- Exact commands from the repository root, working directory and evidence kind:
- Per-case results, executed and skipped counts, logs and artifacts:
- Cleanup owned resources only; confirm retained evidence:

## Controls and maintenance

- Known fault and first expected mismatch:
- Correct version, adjacent case and missing dependency:
- Last validated commit, runner and receipt references:
- Limits and triggers for revalidation (runner, service, data or contract change):

No new gate is enabled by this document. Remove stale inventory and unverified instructions before adoption.
