---
name: mw-formal-verify
description: Decide whether to model a stateful invariant, discover existing formal checks, draft a scoped plan or revalidate the model after a change. For concurrency, retries, ownership, ordering and finite protocols; not routine UI changes.
---

# Check a property across possible executions

**When.** Honor an explicit proof requirement. Otherwise use this only if examples cannot discriminate an important risk: e.g. a completion arriving between two operations, duplicate effects, stale writers or a state from which progress is impossible. A model file is a lead, not a requirement. A deterministic calculation usually needs boundary or property tests instead.

**Discover and scope.** Use `mw verify-plan --at <base-sha>`; read the existing specification, tool version, configuration, invocation and matching code. `mw verify-plan --draft formal` proposes `docs/formal-verification.md` only if there is no known guide. Do not install a prover, change a gate, spend quota or introduce a new dependency on discovery. If required tooling is missing, report blocked, not proved.

**Model.** State one property in ordinary language. Map initial state, actions, identity and observable effects to exact code locations. Never model two interruptible code steps as one atomic action. Include retries and cancellation. Distinguish safety (nothing forbidden happens) from liveness (eventual progress under stated fairness). Write down bounds, omitted behavior and assumptions. Confirm at least one nontrivial execution reaches the state of interest.

**Challenge.** In an authorized disposable copy introduce one implementation fault. Follow the code-to-model mapping; a model-only change tests the model, not that mapping. Require an actual counterexample to the intended property; parser errors, timeout, unknown, empty exploration and unsupported features do not count. Replay the shortest trace against implementation tests. Restore the correct implementation and model and check the same property and scope. Use the existing repository command via `mw verify --kind analysis -- <command>` at the exact commit. Preserve model, configuration, tool version, explored states or proof result and trace. The receipt records execution, not mathematical validity.

**Maintain.** After changes to writers, transitions or side effects, compare code and model with the last verified commit. Recheck reachability and the faulty control. Classify drift, implementation fault, tool failure or documented contract change; record the synchronized commit. Never weaken a property to remove a counterexample. Bound conclusions: examples, exhaustive finite exploration and a machine-checked theorem are different evidence. Keep real product tests and gates.

For a dependency-free teaching example see `examples/handoff.py` with `read-first` and `watch-first`. It checks only a finite ordering model; it does not certify Paseo.
