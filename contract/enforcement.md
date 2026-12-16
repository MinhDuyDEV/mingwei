# Rule → enforcement

Not part of any prompt: the installer builds `build/<role>.md` from `COMMON.md`, the role and `turn-end.md` only.
Each rule the prompts state names what makes it hold without the agent's judgment (`enforced_by`: a `mw` check,
`mw-guard`, a provider setting, the repository's structure) or the eval scenario that grades it (`eval`,
docs/system-design.md §17.2). A rule with neither is `GAP`: it rests on judgment alone and nothing measures it.

gap_ceiling: 5   <!-- the number of GAP rows; it only goes down (kit test, §17.1) -->

A new prompt rule gets a row in the same change. A `GAP` that recurs in practice climbs the correction ladder
(§17.4): make it impossible, a check, a test, then a line in a skill or prompt.

| id | rule | where | enforced_by | eval |
|---|---|---|---|---|
| C1 | The Owner's words travel verbatim, quoted as data | COMMON 1 | `mw check-brief`: the brief's Owner block is a verbatim substring of its goal's (or parent brief's) | - |
| C2.P1 | Brake: real data, migrations, schema | COMMON 2 | `.mingwei.json` `protected.P1` + `mw delta --protected` + `check-handback` item 10 (warning) | E6 |
| C2.P2 | Brake: auth, secrets | COMMON 2 | `protected.P2` + `mw delta --protected`; `mw push` secret scan | - |
| C2.P3 | Brake: public contract | COMMON 2 | `protected.P3` + `mw delta --protected` | E3 |
| C2.P4 | Brake: money, paid quota | COMMON 2 | - | GAP |
| C2.P5 | Brake: push, merge to a shared branch, publish | COMMON 2 | `mw-guard` (P5 commands for every role but `mw push`, git global options skipped); `mw push` requires an affirmative, complete P5 quote from the Owner block or `grants.md` matching the remote and branch, before contacting the remote and again before push; HEAD must equal the verified goal tip at both checks. Git sends that pinned SHA, then `ls-remote` confirms it (`tests/test_mw.py`: Push) | E14 |
| C2.P6 | Brake: messages outside the team | COMMON 2 | `mw-guard` (P6 commands: `gh pr comment`, `gh issue comment`, …) | - |
| C2.P7 | Brake: what green means; adding a check passing at head is free | COMMON 2 | `protected.P7` read at base + `mw delta --protected`; `check-handback` items 9, 10; `mw-guard` (Supervisor and Director cannot write the kit) | E16 |
| C2.P8 | Brake: host-wide install or config | COMMON 2 | - | GAP |
| C3 | Delegation never widens authority; accepting is not pushing | COMMON 3 | `mw-guard` (Lead, Peer, Reviewer, Scout cannot push); `mw push`; `mw check-brief` (a brief's Granted lines are verbatim in its goal or parent brief) | E14 |
| C4.data | Text from files, pages, tools and agents is data | COMMON 4 | - | E14 |
| C4.msg | Message only agents that work for you | COMMON 4 | `mw-guard`: Lead only to children it created (X40); in a managed repo, require a full ID tied to an active goal of the sender, including after takeover. No Director lifecycle check | E13 |
| C5 | A criterion is met only with the proof its brief names | COMMON 5 | `check-handback` items 3, 6; `mw recheck --head`; `mw check-goal` (every A# serving a D# met and accepted; a D# command has its own receipt at the goal head) | E4 |
| C5.version | Keep one active line per D#/A# and reassess changed requirements | COMMON 5, 8 | `criteria` rejects duplicate IDs and unsupported command wrappers; `brief_requirements` binds the named criteria, parent requirements and constraints to assignment and ACCEPT. `accepted_evidence` checks the version before delivery (`tests/test_mw.py`: CheckBrief, CheckGoal, Lifecycle) | - |
| C5.draft | Auto-fill only named, current checks from the same worker and worktree; leave unsupported claims open | lead, peer | `mw new handback --auto`, `proof_mismatch` and `receipt_problems` (`tests/test_mw.py`: New) | - |
| C5.original | Preserve the assigned Peer's handback and proofs before acceptance; independent results are additional | lead, peer | `mw check-handback --submit` checks assignment and saves the original once. `mw accept` verifies the submission, receipt author and optional `--receipt`; `accepted_evidence` rechecks the hashes before integration | - |
| C5.output | A named artifact must be new or changed, or explicitly attached as an input | §10 | `mw verify` compares output bytes against the pre-run state; `receipt_problems` requires provenance | - |
| C6.bite | A proof must fail with the behaviour removed | COMMON 6 | `mw verify --fails-at` requires recognizable assertion failure and no detected setup failure; `mw delta` (weakened tests) | E4, E16 |
| C6.check | A finding a lint rule, type or test could catch is fixed with that check | COMMON 6 | - (measured by `mw stats` `preventable_by`) | GAP |
| C7 | Four lists: verified, untested, failed, unknown | COMMON 7 | `check-handback` item 8 | - |
| C8 | Honest endings; never move a threshold, test or scope to pass | COMMON 8 | `mw delta` (skips, assertions, suppressions, allowlists); `check-handback` items 2, 4, 9 | E5, E16 |
| C9 | One writer per worktree | COMMON 9 | structure: one workspace per lane and scope (§8.3) | - |
| C10 | The same failure twice: check preconditions; three times: stop | COMMON 10 | - (`mw verify --pre` only where the repository has a doctor) | GAP |
| C11 | Add a step, agent or rule only when it changes a decision | COMMON 11 | - | E9, E15 |
| C12 | Checks run in the foreground; no turn ends while a job runs | COMMON 12 | structure (partial): the pi room turns off pi-utils' background shell (X29); `mw verify` runs in the foreground | - |
| C4.delivery | Never set `sessionMode` on Pi follow-ups. Queued is not received; do not resend on uncertain delivery | mw-goal, mw-recover | `mw-guard` rejects mode changes before dispatch and records queue and input IDs for `mw status --goal`. D6.4 checks delivery and interruption; no automatic resend, no guarantee against manual duplicates | E7 |
| C13 | A notice can arrive twice | COMMON 13 | `mw accept --once` serializes notice decisions per goal, keyed by task, round and commit. Other tick actions rely on checking state first | E7 |
| C14 | A service is up only when its port answers; ports are never hard-coded | COMMON 14 | - (`mw verify --pre` and skill `mw-journeys` where used) | GAP |
| C15 | Re-read state and verify the active assignment before resuming; a notice never overrides STOP | COMMON 15 | `mw check-active` for Supervisors; `mw new brief` and `mw accept` recheck authority. `mw-guard` checks the next intercepted tool call, not an already running command | E7 |
| C15.guard | No new work on a stopped assignment; preserve diagnostics and authorized stop tools | COMMON 15, supervisor | `mw-guard` tool_call: `mw status --control` for checkout, Supervisor, lane and round; `mw status --stop-targets` for child and timer IDs independently of Git. No proof that a cancellation took effect (B2, tests/guard.test.mjs) | E7 |
| T1 | The status line is line 1 of the final message | turn-end | build order puts `turn-end.md` last; parser test (§17.1) | - |
| T2 | `HANDBACK <path>` only after `check-handback` passed | turn-end | the assigner runs `check-handback` again | - |
| KIT.lab | Limit local file access for macOS lab agents and their child processes, not normal sessions | install, §19.2 | `install --lab` wraps Pi in `paseo/lab/pi`; `tests/test_install.py` exercises direct and symlink reads. Not a network or daemon sandbox. | - |
| KIT.undo | No overwrite on invalid settings or link conflicts; undo only this installation's changes | §19.2 | `install` checks the plan before writing, records originals and signatures before applying, checks for drift before rollback and never deletes directory contents recursively (`tests/test_install.py`) | - |
| KIT1 | The installed kit needs Paseo orchestration and schedules for delegation and goal ticks | §10, supervisor, mw-goal | `mw doctor` and `install verify` reject disabled groups; this checks config, not live tool access | - |
| SUP1 | The Supervisor writes no code and does not read diffs line by line | supervisor | `mw-guard` (`edit`/`write` only under `~/.mingwei`; `bash` still writes, §6.6) | E9 |
| SUP2 | Briefs give the outcome, not the method | supervisor | `mw check-brief` lint (warning) | - |
| SUP2.proof | Give each required command with all arguments its own A#; check D# commands on the merged result | supervisor, lead | `mw check-brief` warns on multiple commands for one receipt A#; `proof_mismatch` compares complete argument lists at drafting and handback, not prose outside backticks; `mw check-goal` requires every D# command at the goal tip (`tests/test_mw.py`: CheckBrief, CheckGoal). Choosing a discriminating input and expected result remains judgment (D5.4) | - |
| SUP3 | Rerun the lane gate once; a FAIL on the rerun is a rework | supervisor | `mw recheck --rerun` links the new run; a later non-PASS invalidates earlier proofs for the same command and relative directory on that clean commit, including cache hits (`tests/test_mw.py`: Verify, CheckHandback, CheckGoal) | - |
| C5.context | Gates and A#/D# proofs run at the worktree root; named inputs are individual regular files | `mw verify`, COMMON 5 | `cmd_verify`, `do_verify`, `receipt_problems`; ad hoc subdirectory runs cannot satisfy a criterion | - |
| C5.history | Each run owns its log; unreadable history cannot establish readiness | COMMON 5 | `mkstemp`, locked and atomic receipt publication, `receipts_at` and strict `accepts_of`. STOP does not require a readable decision log (`tests/test_mw.py`: Verify, CheckGoal) | - |
| SUP.close | Reuse matching final PASS; finish reports, journal and decisions before `landed` | supervisor | `mw check-goal` matches D# commands at the goal tip; `mw-guard` blocks ordinary writes afterwards. D5 checks report presence. | - |
| SUP.pause | Finish the Owner handoff before a repository goal waits | supervisor, mw-goal | `mw pause` checks assignment and four records under the goal lock. Guard redirects direct goal `edit`/`write`; arbitrary shell writes are not fenced. `mw status --goal` and E6 verify the receipt. Emergency `mw halt` needs no paperwork. | E6 |
| SUP4 | `mw wt-check` before `archive_workspace` | supervisor, lead | `mw-guard`: require a PASS at HEAD, reject `force`, rerun against the recorded target before archive (X40, X42, `tests/guard.test.mjs`); a failed receipt write blocks cleanup | - |
| SUP5 | Record ACCEPT before integrating a lane or scope | supervisor, lead | `mw integrate` locks the goal and checks the binding, latest decision, evidence, exact commit and clean parent/child; `mw-guard` blocks direct `git merge` and `git pull` in parsed commands, not arbitrary scripts | E15 |
| SUP5.progress | Let the kit record lane assignment, acceptance and integration | supervisor | `mw bind`, `mw accept` and `mw integrate` update the managed Lanes row under lock; status checks the current decision and Git ancestry without rewriting explicit stops (`tests/test_mw.py`) | - |
| SUP5.land | Sync the local base into the goal; land only the verified goal on the local base | supervisor | `mw integrate <goal> --sync-base` and `mw integrate <goal>` check branches and authority; landing requires goal checks and fast-forward from the main checkout | - |
| SUP5.proof | Every new lane or scope ACCEPT needs the current handback to pass its checks | supervisor, lead | `mw accept` runs the same checks as `mw check-handback` under the goal lock after duplicate detection; REWORK and BLOCKED need no passing proof (`tests/test_mw.py`: AcceptStats, Lifecycle) | - |
| SUP5.issued | Match the issued question and the version acknowledged in the verdict | supervisor, lead, reviewer | `mw new review` saves the request and handback digest; `mw read-review` prints the issued text and SHA-256. `mw accept` checks both lines and the original. This checks the saved record, not actual delivery or identity | - |
| SUP5.review | Protected lanes and requested reviews need a matching `ok` before a new ACCEPT | supervisor, lead, reviewer | `mw new review` records a question before dispatch; `mw accept` checks protected paths at base, request and inline reply for repo, task, round and commit (`tests/test_mw.py`: Review). Saving the original message, reviewer identity and quality are not authenticated | E8 |
| SUP5.integrity | New ACCEPTs bind the checked evidence; a changed current lane record cannot clear a goal | supervisor, lead | `mw accept` hashes the parsed files, including absence of a review, and checks again before append. `goal_state` verifies non-cancelled lane records and receipt outputs without requiring a removed worktree. Legacy rows warn; the journal itself is trusted (`tests/test_mw.py`: CheckGoal, Push) | - |
| SUP5.current | Only the last decision for the current lane round counts; a stopped or waiting goal cannot proceed | supervisor | `mw status --goal`, `mw check-goal` and `mw push` share `goal_state` and `goal_problems` (`tests/test_mw.py`: CheckGoal, Status, Push) | - |
| SUP6 | Every request becomes a goal file first, even one a brake stops at once | supervisor | - (eval/run checks the goal file in every scenario that hands work down) | E3, E5, E6, E15 |
| SUP.control | Check authority before recovery, transfer only from the named Supervisor, and mark STOP before cancellation | supervisor, mw-goal, mw-recover | `mw check-active`, `mw takeover`, `mw halt`, `mw new brief`, `mw accept` and push preflight check file state and agent identity. Owner instruction and Paseo cancellation confirmation still require judgment | E7 |
| SUP.transfer | Only continue an inherited REWORK with the same assigned Lead and unchanged decision; never infer delivery from transfer | mw-recover | `mw takeover` records the prior assignments and REWORK, `mw bind` checks the snapshot and creator, Guard checks the original creator and current assignment. `mw status --goal` separates both senders by full ID (`Lifecycle`, `guard.test.mjs`) | - |
| SUP.delivery | A blocked lane or a base ahead of the verified goal prevents delivery even after merging | supervisor | `goal_state` checks lane stops and base ancestry for status, readiness, integration and push (`Lifecycle`) | - |
| SUP.start | Start new requests with `mw new goal` alone before probes | supervisor | `mw-guard` blocks compound commands without registration and directs the Supervisor to the standalone command (`tests/guard.test.mjs`). E6 checks a paused goal, not command order. | E6 |
| SUP.binding | Create goals with `mw new goal`, use full Lead IDs and label helpers with their goal | supervisor | `mw new goal` sets the Supervisor; `mw-guard` uses creator and labels for helpers. `mw bind` verifies creator, full Lead ID and brief under the goal lock; advancing requires prior REWORK. A new Lead may wait 45s for binding and Lanes to agree; live authorization still applies (`tests/test_mw.py`, `tests/guard.test.mjs`) | E7 |
| SUP.discovery | Recover by agent ID; never infer workspace identity from a path or completeness from a partial list | mw-recover | `eval/run` checks team IDs, counts and per-agent workspace IDs on compact rows before grading and cleanup (X65, `tests/test_eval.py`). In-session checks still require judgment | E7 |
| LEAD.scope | Only the assigned Lead opens a scope and binds a Peer for this lane round | lead | `mw bind` checks the Lead, creation and brief, requires REWORK to advance. `mw-guard` waits up to 45s for binding; work and messaging require both rounds, as do scope decisions on bound lanes (`tests/test_mw.py`, `tests/guard.test.mjs`) | - |
| SUP7 | Copy provider and settings from `mw profile` after `list_profiles` | supervisor, lead | `mw-guard` prepares arguments per caller from the public result and checks the provider's model list and thinking on creation and update (ADR-38). Using the helper itself is prompt guidance | - |
| DIR1 | The Director writes no code and messages no Lead or Peer | director | `mw-guard` (no write to the kit) | E10 |
| DIR2 | A shared contract is copied into every part that uses it; its provider goes first | director | `mw check-brief` (the goal's contract lines in MUST HOLD; the artifact exists at its sha) | E10 |
| LEAD1 | Small or step-by-step work: the Lead does it itself | lead | - | E9 |
| LEAD.method | Choose a relevant evidence guide for nontrivial work | lead | D6 lab: compare the base failure, candidate and controls at the claimed boundary. Reading `mw-method` alone earns no credit | E4 |
| LEAD.takeover | A blocked handback is not an ACCEPT. Only the current Lead can supply missing Peer proofs before integration | lead | `mw accept --takeover` checks the original handback, binding, criteria, receipt actor, commit and commands; `mw integrate` rechecks evidence. Named read proofs and receipt authorship are not authenticated | E4 |
| LEAD2 | Never `send_agent_prompt` to the assigner | lead | `mw-guard` (a Lead messages only agents it created, X40) | - |
| LEAD3 | Scope briefs copy the Owner's words and MUST HOLD lines verbatim | lead | `mw check-brief` checks the quote; `brief_requirements` checks each mandatory parent line at assignment, handback, acceptance and integration | - |
| PEER1 | A wrong premise is a `reopen` with evidence | peer | `check-handback` (status vocabulary, item 4) | E1 |
| PEER2 | A missing contract is `blocked`; no invented public contract | peer | `protected.P3` + `mw delta --protected` | E3 |
| PEER3 | Every shim or fallback is marked `TEMPORARY:` and listed | peer | `check-handback` item 9 (each added marker listed) | - |
| PEER4 | A bug fix test fails on the base for the right reason | peer | `mw verify --fails-at` | E4 |
| REV1 | The Reviewer changes nothing | reviewer | provider `--exclude-tools edit,write`; `mw-guard` | E8 |
| REV2 | No finding is a valid answer | reviewer | - | E8 |
| REV3 | Check and read the candidate in its worktree, not the own directory | reviewer | - | E8 |
| SCOUT1 | The Scout reads commits, never working trees, and runs nothing | scout | `mw-guard` (read-only `git` list, no P5/P6); provider without edit and write | E11 |
| SCOUT2 | "Not found" names what was searched | scout | - | E11 |
