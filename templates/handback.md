---
schema: 1
id: G07-a
round: 1
status: completed   # completed | partial | not_done | reopen | dependency | blocked
base: <sha>
head: <sha>
branch: mw/G07-a
goal: none          # a Director's part: absolute path of your repository goal
---
## Criteria
- A1: met — receipt: <path>
- A2: met — read: <path:line>
- A3: not_checked — <reason>
<!-- a Director's part: each criterion is `met — goal` once `mw check-goal` passes at head -->
## Changed
- <path> (one line per changed path, as `git diff --name-only base..head` lists it; globs allowed)
outside expected area: <paths> | none
## Verified
<!-- For a regression, identify the base log and the expected vs observed failure. Note any unverified surface.
     If a method changed a decision, name the principle and the change. A method name is not evidence. -->
## Untested
## Failed
## Unknown
## Reopen / Dependency / Blocked
## Temporary
- path:line — TEMPORARY: removed when … (every marker the diff adds)
## Suppressions
- path:line — why its cause cannot be fixed now (each lint or type suppression the diff adds, and each line added to an
  `allowlists` file; `mw check-handback` fails on one left out)
## Checks added
- path — the lint rule, type or test, what it catches; it passes at head, so P7 needs no grant
## Findings
- [fix-now|known|drop] …
