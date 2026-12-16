# Formal verification guide — draft for Owner review

<inventory>

## Claim and scope

- Property, why examples are insufficient and the decision it affects:
- Initial states, actors, effects and each atomic step mapped to one indivisible implementation step:
- Safety or progress, assumptions, fairness, bounds and omissions:
- Non-vacuity: reachable state or witness exercising the claim:

## Reproducible check

- Existing model, configuration, tool and pinned version (or missing):
- Exact root command, timeout, budget and inputs:
- Isolated implementation fault, how the model tracks it, expected counterexample and replay test:
- Corrected run at the same scope; explored states, proof output or unresolved result:
- Last commit matching code to model, last validated commit, logs, receipts and remaining product tests:

Revisit when a writer, event, transition, assumption, dependency or tool changes. Do not infer an unbounded theorem from finite exploration. No gate or permission changes here.
