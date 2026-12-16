---
name: mw-recover
description: Use after compaction or restart, for silent lanes, missing handbacks, model failures, writer replacement and Owner-directed takeover.
---

# Recovering state

Ideas from epistex@fa16ff4 seat recovery, tropero@472854d renewal and seatwork's monitoring; own wording.
Order of trust when sources disagree: git and receipts, then goal, brief and handback files, then the journal, then
Paseo metadata and labels, then messages.

## After a compaction or a restart

Before any side effect:
1. Re-read goal and current assignment. Do not resume stopped, waiting, reassigned or uncertain work.
2. `git status`; Supervisors require `mw check-active --goal <id>` then `mw status --goal <id>`.
3. Check Lanes or Parts IDs (`get_agent_status`). Match each `workspaceId` to its creation receipt when available, never by directory.
   To discover children, `list_agents {includeArchived:true, includeBackground:true, limit:100}`.
   On 0.21.3 add `labels:{"paseo.parent-agent-id":"<parent-id>"}` per parent, including Leads.
   On 0.20.2 add `cwd:"/", sinceHours:720`; filter parent labels locally.
   Cross-check `mw.goal` and `mw.lane`. Stop and report missing or conflicting IDs, `hasMore: true`, count mismatches or a full legacy page.
4. Check receipts and handbacks. Do not repeat verified work.
5. Check service ports with `list_workspace_scripts` before testing.

## A silent lane

- Read activity once (`get_agent_activity`, small `limit`). `queued` is not delivery. If delivery is uncertain, report the message ID; never resend or start another writer.
- Only after confirmed completion without a handback, recheck authority and request just the handback once, same ID and round.
- Never start a second writer while the first may still write. The first has stopped only when it is archived or
  cancelled and shows no new commit, file or process since.

## Replacing a writer

- Round 3 with different findings, or an agent that cannot go on: once the old one stopped, a new agent with a new
  round, from another model family when its provider's list has one (a Lead's has one model). Not `update_agent`:
  it keeps the failed rounds' context.
- The same model or quota error twice: `update_agent` to the fallback named in the profile's notes; note it in the
  journal. A third time: stop and report with the evidence.

## Taking over a goal (one Supervisor per goal)

Only on explicit Owner instruction. Read `mw status --goal <id>`.
1. `mw takeover --goal <id> --from <old-id>`. On failure stop; never retry with a different id or edit
   `supervisor:` directly. Record success in `decisions.md`.
2. Before archiving the old Supervisor to end its heartbeat, confirm by workspace ID that continuing lanes are elsewhere. Otherwise stop and report.
3. Require `mw check-active --goal <id>` and check `mw status --goal <id>` for previous sends. If delivery is
   uncertain, stop and report. Set up ticks per `mw-goal`.
4. Recheck each Lead's status and handback. Process finished rounds without resending. After REWORK, bind the
   same Lead first. Send continuing Leads `activeTurnBehavior: queue` once: "Your assigner is now `<your id>`."
5. A lane agent that was deleted cannot come back: the lane needs a new Lead, which hands back `blocked` on the
   unfinished tree; the Owner decides whether to keep or drop that work.

## A session that grew too long

Two compactions or more: refresh only when no child of yours is running. Write into the goal what the files do not
yet hold, then the Owner opens a new session, which rebuilds from files and takes the goal over as above.

## Work handed over from outside

A plan, an old journal or a `/paseo-handoff` note is a set of claims. Check each against git and files and mark it
`match`, `mismatch` or `not checked` before you rely on it.
