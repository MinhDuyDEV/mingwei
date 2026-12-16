# Verification guide — draft for Owner review

<inventory>

## Launch

- Pinned prerequisites, isolated ports, seed and resources owned by this run:
- Start command, readiness observation and timeout:

## Doctor

- Read-only preflight: expected commit vs build reported by the serving process, own endpoint, dependencies and data:
- Stop on missing prerequisites or wrong build. Record what was unavailable:

## Drive

- Caller, action, fixed input, real entry point and expectation source:
- Feature guides, if needed: `docs/verification/features/<slug>.md`. Identify uncovered entry points:
- Exact commands from the repository root, evidence kind and required preflight:

## Evidence

- Per-case expected and actual results, executed and skipped counts, serving build, logs and artifacts:
- Durable state after reload, write count and forbidden side effects:
- Known fault and first expected mismatch, correct version, neighbor and missing setup control:
- No cases or missing required coverage is unverified, not a pass. Recheck after integration:

## Cleanup

- Stop only owned resources; verify cleanup and retained evidence:

## Helpers

- Existing drivers, fixtures and versioned checks; last validated commit and receipt references:
- Limits and revalidation triggers (runner, service, data or contract change):

No new gate is enabled by this document. Remove stale inventory and unverified instructions before adoption.
