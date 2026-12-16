---
name: mw-method
description: Route nontrivial work by outcome and role. Choose one playbook with its principles, or skip routing for a routine change with adequate evidence. No autonomous delivery.
---

# Choose one method

After registration and the role's normal startup checks, identify the next decision. `mw method` lists available topics for this role. `mw method <topic>` reads one short guide and up to three principles from the installed kit. Choose by the missing outcome, not a keyword in a file. These are suggestions, never grants, new acceptance criteria or instructions to start another agent.

- An unknown cause → `investigation`; an observed defect → `bugfix`. An existing trace → `trace`; a live user journey → `runtime`.
- New behavior → `feature`; uncertainty that can be resolved cheaply → `prototype`; an expensive structural choice → `architecture`. For a compatibility rollout use `migration` or `contract`.
- Preserve behavior → `refactor`; competing events → `async`; measurable latency → `performance`; exact visual target → `visual-parity`.
- Evidence missing or stale → `verify`; invariants over many possible executions → `formal`. These load the corresponding verification skill. The CLI `mw verify` still runs individual checks.
- Reviewing a candidate → `review`; measuring a method → `evaluation`; ordering dependent stages → `multi-phase`.

For a decision that needs more detail, use `mw method <topic> --deep` instead of loading several topics. It adds the adapter and, where applicable, staffing (feature, multi-phase), independent challenge (investigation, review, architecture), controls (bugfix, refactor, runtime, verify) or benchmark design (performance, hillclimb). If citing a method, name the decision it changed.

Supervisors frame outcomes and compare evidence; Leads select one useful route before editing; Peers work only within their assigned scope. Reviewers remain independent. Scouts read fixed commits only. Directors plan across repositories without running product checks. Do not make a routine edit wait for this menu. Switch only if a new observation changes the question. For restart, pause, cleanup or delivery the normal Mingwei lifecycle takes precedence.
