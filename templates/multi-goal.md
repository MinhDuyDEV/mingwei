---
schema: 1
id: M03
repos: [<repo_id>, <repo_id>]
status: running         # open | running | waiting_owner | landed | cancelled | abandoned
director: <agent id>
---
# M03 · <YYYY-MM-DD>
## From the Owner (verbatim)
> …
## Goal
<observable outcome>
## Why / Not now
## Done when
- D1 <observable outcome across repositories>
<!-- Put repository-specific commands in part A# entries. A command here must also be required by a serving part. -->
## Not allowed
P1–P8 outside Granted. No remote delivery of Director parts.
## Granted
none
## Shared contract
<!-- Leave empty if independent. For a dependency put the provider first in Order. After its ACCEPT, use:
- artifact: <repo>:<path>@<full-accepted-head>
- provider check: `<command>`
- consumer check: `<command>`
Use `- artifact: none` plus explicit prose only when no machine-readable contract exists.
Consumers copy all lines verbatim to MUST HOLD and run their integrated check with --with <provider worktree>. -->
## Order
1. M03-a — provider first
2. M03-b — consumer
## Unknowns → check that resolves each
## Ticks
cadence: 0 * * * * · expires: 24h · heartbeat id: …
## Parts
| part | repo | supervisor | goal | round | serves | status |
|---|---|---|---|---|---|---|
| M03-a | <repo_id> | - | - | 1 | D1 | planned |
| M03-b | <repo_id> | - | - | 1 | D1 | planned |
## Last human dependency
