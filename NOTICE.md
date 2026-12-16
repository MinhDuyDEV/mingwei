# Notices

| Part | Source | How it is used |
|---|---|---|
| `roles/lead.md`, `roles/reviewer.md`, `roles/supervisor.md` | litter (github.com/MinhDuyDEV/litter @ `33dee19`) `templates/litter/prompts/{lead,reviewer,supervisor}.md`, which are adapted from piggery (github.com/sting8k/piggery) | a few sentences reused; piggery MIT notice below |
| `roles/director.md`, `roles/lead.md`, `roles/supervisor.md` | paseo-team-orchestration (github.com/Minnyat/paseo-team-orchestration @ `862f01f`) `skills/paseo-team-lead/SKILL.md` | the Scout threshold "more than one file or a screen of output" reused; MIT notice below |
| `tools/mw`, `eval/run` | litter (github.com/MinhDuyDEV/litter @ `3f71037`) `tools/litter.py`, `tools/eval.py`, the Owner's own repository | `verify`, `recheck`, `delta`, `check-handback`, `accept`, `push`, `wt-check`, `stats`, `doctor` and the eval loop started there; first line of each file says so |
| `skills/mw-goal`, `skills/mw-adopt-repo` | poteto-kit (github.com/epistex-dev/poteto-kit @ `7d0e290`) `automation/goal-ticks.md`, `ADOPT` (MIT) | ideas only, own wording; first line of each skill says so |
| `skills/mw-method`, `skills/mw-verify`, `skills/mw-formal-verify` | Cursor pstack (cursor/plugins @ `0a7e681`, MIT), `docs/research/pstack-slp.md`, `docs/research/pstack-full-review.md` (same pstack tree at `ddb8f8d`) and Mingwei lab results | Method and principle names for mapping; ideas only, original guidance and finite handoff example. No upstream scripts or prompts installed. |
| `skills/mw-recover` | epistex (`fa16ff4`, no license), tropero (`472854d`, Apache-2.0), seatwork | ideas only, own wording |
| `contract/`, `roles/`, `templates/` | tropero (Apache-2.0), poteto-kit (MIT), paseo-slp-plugin (MIT), paseo-team-orchestration (MIT), paseo-supervision (Apache-2.0), Paseo (Apache-2.0); epistex and alliance-work (no license) | ideas only, own wording; sources per rule in `docs/system-design.md` (source table) and `docs/research/` |

Checked 2026-12-07, again after adding `roles/director.md`, `roles/scout.md`, `templates/multi-goal.md` and
`templates/scout-brief.md`, and again on 2026-12-08 after design v4.3 (17 files, including `contract/enforcement.md`):
no run of eight or more words in `contract/`, `roles/`, `templates/` matches epistex (`fa16ff4`) or alliance-work
(`f9fc871`). The same check finds 57 such runs in `docs/research/epistex-alliance.md`, which quotes epistex on
purpose, so it does detect copying.

## piggery: MIT License

Copyright (c) 2026 sting8k

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.

## paseo-team-orchestration: MIT License

Copyright (c) 2026 Minnyat

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.
