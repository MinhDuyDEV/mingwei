---
name: mw-goal
description: Use for mingwei goal heartbeats, ticks, lane notices and recovery. Act only on verified change.
---

# Goal ticks

Ideas from poteto-kit@7d0e290 `automation/goal-ticks.md` (MIT) and seatwork's monitoring; own wording.

## Start the ticks

- Require `mw check-active --goal <id>` for repository goals. A Director's part gets no heartbeat.
- `create_heartbeat` with cron `*/30 * * * *`, `expiresIn: "10h"`, and this prompt (paths only, never state):

  ```text
  Automated tick, not the Owner and not an approval. Use skill mw-goal (tick).
  Goal: <absolute goal path>. Check authority and existing decisions first. Act only on change.
  ```
- Under `## Ticks` write `cadence: */30 · expires: 10h · heartbeat id: <id>`, and `schedule id: <id>` per
  schedule, so `mw halt` can stop them.

## Each tick

1. Before acting on any tick or notice, require `mw check-active --goal <id>` (repository goals). On failure,
   do not resume. Read `mw status --goal <id>`, git, journal, receipts, `accepts.jsonl`. Skip handled work by
   id, round and commit. Check each current Lanes id with `get_agent_status`.
2. Read the assigned agent's own last reply (`get_agent_activity`, small `limit`). Silence, `closed`, `idle`
   or `aborted` alone proves no restart. A `queued` message may still arrive. If delivery is uncertain, report its ID;
   do not resend. Only after confirmed restart interruption with no handback, pending message or prior retry,
   recheck authority and `queue` once without `sessionMode`:

   ```text
   Automated restart notice, not approval. Check the goal is active and your assignment current. Re-read
   <brief path>, git status, receipts, agents and services. Continue only unfinished work.
   ```
3. A last message `QUESTION` with no answer under `## Answers` yet: answer it as on a notice. A question asked
   while Paseo followed the agent is not reported on its own.
4. Review an undecided `HANDBACK` per role. For repository lanes use `mw accept` with `--once`.
   Already recorded: skip. Conflict: stop and report; never retry without `--once`.
5. Merge accepted lanes into the goal branch; after the batch, `mw verify --gate full` once there, then
   `mw check-goal`.
6. Open the next lane of the Roadmap only inside Granted and only when `mw status` shows a free stack.
7. Append to `journal/<YYYY-MM>.md` (`mw status` reads the header):

   ```text
   ### tick <goal id> <UTC time, e.g. 2026-12-09T10:30Z>
   Running: … · Done since last tick: … · D met: N/M · Next: … · Stuck: … · Needs you: …
   ```

## Movement and the Owner

- Movement is an item changing state; time passing is not. Two ticks in a row without movement: tell the Owner
  with the report format.
- Tell the Owner at once on a forbidden action touched, a security or data-loss risk, or cost beyond the estimate.
- Never edit D# to match what was reached. At night do only what needs no product decision.

## Ending the ticks

- All that is left waits on the Owner: one `## Last human dependency` entry (what, why not you, evidence, what
  next). For repository goals save both reports and log the goal ID in journal and decisions. Run `mw pause --goal <id>`;
  fix missing records before `delete_heartbeat`. Explicit STOP still comes first.
- The heartbeat expires before the goal is done: the last tick writes an "out of time" report (D# met, lanes in
  flight, what you need) and follows the same pause steps. Do not extend it yourself.
- The goal lands, is cancelled or abandoned: `delete_heartbeat`, pause its schedules.

## A Director's goal M

The same loop over the Parts table instead of Lanes, with cron `0 * * * *`; part acceptance uses `proof: goal`.
