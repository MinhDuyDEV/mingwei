# Formal verification guide — draft for Owner review

<inventory>

## Claim and scope

- Property, why examples are insufficient and the decision it affects:
- Initial states, actions, actors, effects and their implementation locations:
- Safety or progress, assumptions, fairness, bounds and omissions:
- Non-vacuity: reachable state or witness exercising the claim:

## Reproducible check

- Existing model, configuration, tool and pinned version (or missing):
- Exact root command, timeout, budget and inputs:
- Faulty control, expected counterexample and replay as an implementation test:
- Corrected run at the same scope; explored states, proof output or unresolved result:
- Last validated commit, logs, receipt references and remaining real-world tests:

Revisit when a writer, event, transition, assumption, dependency or tool changes. Do not infer an unbounded theorem from finite exploration. No gate or permission changes here.
