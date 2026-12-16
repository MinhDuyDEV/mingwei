---
schema: 1
id: G07-a                # lane G07-a · scope G07-a1 · a Director's part M03-a
round: 1
base: <sha>
branch: mw/G07-a         # a part has `repo: <repo_id>` instead of branch and worktree
worktree: <absolute path of the worktree>
handback: <absolute path>/lanes/G07-a/handback-r1.md
---
## From the Owner (verbatim; said to the Supervisor or Director, not to you)
## Granted (verbatim from the goal or parent brief; none if empty)
## Outcome and why
## Done when
- A1 … (serves D1; proof: receipt)
- A2 … (serves D2; proof: read)
<!-- proof: receipt (default) | read | gate.quick | gate.full | goal (every criterion of a Director's part) -->
<!-- One line per A#. For a behavior check: input → expected result — `<command>` (serves D1; proof: receipt).
     Put the complete command inside the backticks, including paths and flags. Prose outside them is not matched.
     Use `mw verify --kind runtime -- <command>` or `mw verify --kind test --fails-at <full-base-sha> -- <command>`
     to require those receipt fields. To require preflight include --pre 'make doctor' before the command separator.
     Replace placeholders. No other wrapper flags; specify named gates separately.
     Use a full commit ID, never a branch. Put notes outside the proof. Check served parent commands in `mw check-brief`.
     A gate proof stands alone. For read evidence after the dash use `path:line`, not a command.
     Multiple commands on one receipt A# are alternatives. Give each required command its own A#.
     After binding, change criteria only in a new round. A scope copies each parent MUST HOLD line verbatim. -->
## MUST HOLD (with source)
## ALREADY DECIDED (with reason; reopen with evidence)
## Known facts (path:line or command)
## Unknowns
## Expected area (a hint, not a fence)
## Reopen the plan if…
## Previous rounds (findings, rejected candidate sha)
## Answers (written by the assigner before notifying you; newest last)
