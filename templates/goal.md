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
<!-- Advisory discovery only, not new requirements or permission: <verification-hints> -->
## Done when (set by whoever gave the goal: the Owner, or a Director's brief; never edited to fit results)
- D1 <observable> — `<command>` or <where to look>
- D2 …
<!-- If the assigner requires a behavior check on the merged result, name it here upfront.
     Each command in backticks after the dash needs its own PASS at the goal branch head (mw check-goal).
     A raw command matches any kind. To require more, use `mw verify --kind runtime -- <command>` or
     `mw verify --kind test --fails-at <full-base-sha> -- <command>`. Replace placeholders; full commit IDs only.
     If setup must be checked, include --pre 'make doctor' before the command separator, using the real check.
     Keep commands together after one dash. Rerun runtime checks on the goal branch after the last integration,
     even when the lane and goal have the same SHA. Confirm the actual serving build and executed cases.
     One active line per D#. Move replaced lines to History; review affected lanes in a new round. -->
## History (superseded criteria and the Owner's decision)
## Not allowed
P1–P8 outside Granted (default) · <extra>
## Granted
- <P#>: "<the Owner's words, verbatim from the block above or grants.md>" — <scope>, <date> | none
<!-- Local landing is not P5. For push, quote a complete Owner sentence naming the remote and branch, e.g. "push origin main". -->
## Unknowns → check that resolves each
## Roadmap (long goals)
1. <lane outcome> — why first
## Ticks (long goals; none when `parent` is set: the Director ticks)
cadence: */30 · expires: 10h · heartbeat id: …
## Lanes
| lane | owner | profile | branch | round | serves | status |
## Last human dependency
