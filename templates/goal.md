---
schema: 1
id: G07
repo: <repo_id from .mingwei.json>
status: open            # open | running | waiting_owner | landed | cancelled | abandoned
supervisor: <agent id>  # the one Supervisor that acts on this goal; a new one rewrites it on takeover
parent: none            # a Director's part id (M03-a) when the goal came from a Director's brief
base: <base branch>
branch: mw/G07
---
# G07 · <repo> · <YYYY-MM-DD>
## From the Owner (verbatim)
> …
## Goal
<one sentence: the smallest useful outcome; the rest goes under Not now or the Roadmap>
## Why / Not now
## Done when (set by whoever gave the goal: the Owner, or a Director's brief; never edited to fit results)
- D1 <observable> — `<command>` or <where to look>
- D2 …
<!-- a D# with a command in backticks is met only with a PASS receipt of exactly that command at the goal branch head (mw check-goal) -->
## Not allowed
P1–P8 outside Granted (default) · <extra>
## Granted
- <P#>: "<the Owner's words, verbatim from the block above or grants.md>" — <scope>, <date> | none
## Unknowns → check that resolves each
## Roadmap (long goals)
1. <lane outcome> — why first
## Ticks (long goals; none when `parent` is set: the Director ticks)
cadence: */30 · expires: 10h · heartbeat id: …
## Lanes
| lane | owner | profile | branch | round | serves | status |
## Last human dependency
