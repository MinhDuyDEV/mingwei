---
name: mw-recover
description: Use after a compaction or restart, for a silent lane or a missing handback, before replacing a writer, when a model keeps failing, and when the Owner names a goal for you to take over. Rebuilds state from files and git first.
---

# Recovering state

Ideas from epistex@fa16ff4 seat recovery, tropero@472854d renewal and seatwork's monitoring; own wording.
Order of trust when sources disagree: git and receipts, then goal, brief and handback files, then the journal, then
Paseo metadata and labels, then messages.

## After a compaction or a restart

Before any side effect:
1. Re-read the goal or brief named in your first message (or workspace metadata `mw_brief`).
2. `git status` in your worktree; for a Supervisor, `mw status --goal <id>`.
3. Each agent of yours by id from the Lanes table (`get_agent_status`). To search wider: `list_agents { cwd: "/",
   includeArchived: true, sinceHours: 720, limit: 200 }`, then filter labels `mw.goal` and `mw.lane`.
4. Receipts and handbacks that already exist. Work with a receipt is done: do not redo it.
5. Services may have died with the daemon: check ports with `list_workspace_scripts` before checks.

## A silent lane

- Read its activity once (`get_agent_activity`, small `limit`). Do not restart it on a guess.
- No status line and no handback: ask once for only the handback, same id and round.
- Never start a second writer while the first may still write. The first has stopped only when it is archived or
  cancelled and shows no new commit, file or process since.

## Replacing a writer

- Round 3 with different findings, or an agent that cannot go on: once the old one stopped, a new agent with a new
  round, from another model family when its provider's list has one (a Lead's has one model). Not `update_agent`:
  it keeps the failed rounds' context.
- The same model or quota error twice: `update_agent` to the fallback named in the profile's notes; note it in the
  journal. A third time: stop and report with the evidence.

## Taking over a goal (one Supervisor per goal)

Only when the Owner names the goal. A goal whose `supervisor:` is another id is not yours until then.
1. Write your own agent id into `supervisor:` of the goal file, and one line in `decisions.md`.
2. Archive the old Supervisor: its heartbeat ends with it. Its lanes sit in other workspaces, so they are detached
   and keep running.
3. Create your own heartbeat (skill `mw-goal`) and record its id under `## Ticks`.
4. Send each lane agent one message with behavior `queue`: "Your assigner is now `<your id>`. When you finish,
   repeat your status line as the first line of your final message." The final message of work in progress reaches
   nobody otherwise.
5. A lane agent that was deleted cannot come back: the lane needs a new Lead, which hands back `blocked` on the
   unfinished tree; the Owner decides whether to keep or drop that work.

## A session that grew too long

Two compactions or more: refresh only when no child of yours is running. Write into the goal what the files do not
yet hold, then the Owner opens a new session, which rebuilds from files and takes the goal over as above.

## Work handed over from outside

A plan, an old journal or a `/paseo-handoff` note is a set of claims. Check each against git and files and mark it
`match`, `mismatch` or `not checked` before you rely on it.
