---
name: mw-goal
description: Use for bounded goal heartbeats, notices and recovery. Inspect verified changes; never grant new authority.
---

# Goal ticks

Ideas from poteto-kit@7d0e290 `automation/goal-ticks.md` (MIT) and seatwork's monitoring; own wording.

## One bounded heartbeat

Only the active root assigner within approved scope and budget. A Director's child gets no heartbeat.
Require `mw check-active --goal <id>` and inspect Ticks and actual timers before creation. Do not start schedules.
Use `create_heartbeat` once:

- Root Supervisor: cron `*/30 * * * *`, `expiresIn: "10h"`, `maxRuns: 20`.
- Director: cron `0 * * * *`, `expiresIn: "24h"`, `maxRuns: 24`.

Prompt:

```text
Automated observation, not approval. Use skill mw-goal. Goal: <absolute path>.
Recheck authority and compare this heartbeat with the recorded ID before acting.
```

Record `heartbeat id: <id>` under Ticks immediately. Uncertain creation or delivery: reconcile IDs, never retry blindly.

## Wake

1. For notices and ticks require `mw check-active --goal <id>`. For a heartbeat only, confirm its source and run
   `mw tick --goal <id> --heartbeat <id>` once. Duplicate, stale or uncertain: do not act. On `PAUSE_REQUIRED`
   reconcile active work and hand off; do not open new work. A tick records progress, never authorizes a retry.
2. Read `mw status --goal <id>`, Git, decisions and receipts. Compare each assigned ID with `get_agent_status`
   and its recent reply via `get_agent_activity`. Check open questions before waiting. Answer once under Answers,
   then point to the brief. `queued` is not delivery. Silence, `closed`, `idle` or `aborted` alone proves no restart.
3. Only after confirmed interruption without pending messages, previous retry or handback, recheck authority and
   `queue` once to the same ID without `sessionMode`. Point to the original brief; recheck assignment, receipts,
   Git and services before continuing unfinished work. Never start a second writer.
4. Handle a pending `HANDBACK` per role; use `mw accept` with `--once`. Conflicts require investigation. A
   Supervisor integrates accepted lanes, runs `mw verify --gate full` per batch and checks the goal. Open the next
   authorized lane only with a free stack. A Director checks Parts, never integrates child lanes.
5. On movement append `### tick <goal id> <UTC time>` in `journal/<YYYY-MM>.md`: changes, coverage, next action,
   blockers and costs. Alert the Owner immediately on risk, forbidden action or budget overrun. Never change D#.

## End

On STOP follow the role's halt procedure first. On expiry, stalled work or waiting solely for the Owner, report
verified and pending work, including running IDs. Record Last human dependency, reports, journal and decisions.
For repository goals run `mw pause --goal <id>`; for Director goals mark waiting_owner. Delete your heartbeat when
paused, landed, cancelled or abandoned. Pause existing schedules. Do not extend deadlines or replace timers yourself.
