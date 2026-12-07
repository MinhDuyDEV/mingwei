---
schema: 1
id: M03
repos: [<repo_id>, <repo_id>]
status: open            # open | running | waiting_owner | landed | cancelled | abandoned
director: <agent id>    # the one Director that acts on this goal; a new one rewrites it on takeover
---
# M03 · <YYYY-MM-DD>
## From the Owner (verbatim)
> …
## Goal
<one sentence: the smallest useful outcome; the rest goes under Not now>
## Why / Not now
## Done when (Owner-owned; never edited to fit results)
- D1 <observable> — `<command>` or <where to look>
- D2 …
## Not allowed
P1–P8 outside Granted (default) · <extra>
## Granted
<verbatim grant, scope, date> | none
## Shared contract (copied word for word into the MUST HOLD of every part that uses it)
## Order
1. <part> — why first (for example: it provides the shared contract)
## Unknowns → check that resolves each
## Ticks
cadence: 0 * * * * · expires: 24h · heartbeat id: …
## Parts
| part | repo | supervisor | goal | round | serves | status |
## Last human dependency
