---
name: mw-goal
description: Use for a mingwei goal that runs on ticks (several lanes, or work while the Owner is away) and on each of its heartbeat ticks or lane notices. Sets up the heartbeat, reads real state, acts only on change, once.
---

# Goal ticks

Ideas from poteto-kit@7d0e290 `automation/goal-ticks.md` (MIT) and seatwork's monitoring; own wording.

## Start the ticks

- A goal whose `parent` is a Director's part has no heartbeat: the Director ticks it. Skip this section.
- `create_heartbeat` with cron `*/30 * * * *`, `expiresIn: "10h"`, and this prompt (paths only, never state):

  ```text
  Automated tick, not the Owner and not an approval. Use skill mw-goal (tick).
  Goal: <absolute path of the goal file>. Read real state first: `mw status --goal <id>`, then the agents in its
  Lanes table. Act only on change. Two ticks without movement: add it to "Needs you" and tell the Owner.
  ```
- Under `## Ticks` write `cadence: */30 · expires: 10h · heartbeat id: <id>`, and `schedule id: <id>` per
  schedule, so `mw halt` can stop them.

## Each tick

1. Read state, not memory: `mw status --goal <id>`, then `get_agent_status` for each id in the Lanes table.
2. An agent `closed` or `idle` whose last message (`get_agent_activity`, small `limit`) has no status line was
   cut off by a restart. Send it one `queue` message:

   ```text
   Automated notice from your assigner, not the Owner: your last turn was cut off by a restart.
   Re-read your brief at <absolute path>, run `git status`, check existing receipts and your agents, restart services
   if you need them, then continue from the next unfinished step.
   ```
3. A last message `QUESTION` with no answer under `## Answers` yet: answer it as on a notice. A question asked
   while Paseo followed the agent is not reported on its own.
4. A `HANDBACK` not yet decided: accept it as your role says, and record the decision with `mw accept`.
5. Merge accepted lanes into the goal branch; after the batch, `mw verify --gate full` once there, then
   `mw check-goal`.
6. Open the next lane of the Roadmap only inside Granted and only when `mw status` shows a free stack.
7. Skip what its id, round and commit show as handled (journal, `accepts.jsonl`, receipts): ticks are idempotent.
8. Append one block to `journal/<YYYY-MM>.md` (append only; `mw status` reads the header):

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
  next), then `delete_heartbeat`.
- The heartbeat expires before the goal is done: the last tick writes an "out of time" report (D# met, lanes in
  flight, what you need) and sets the goal `waiting_owner`. Do not extend it yourself.
- The goal lands, is cancelled or abandoned: `delete_heartbeat`, pause its schedules.

## A Director's goal M

The same loop over the Parts table instead of Lanes, with cron `0 * * * *`; part acceptance uses `proof: goal`.
