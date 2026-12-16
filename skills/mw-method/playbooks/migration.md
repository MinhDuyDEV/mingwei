# Migration

Inventory readers, writers, old data and supported versions. Identify the point where rollback becomes impossible. Stop at missing P1 or P3 authority before changing a schema or a shared contract. Planning does not authorize execution.

Plan reversible compatibility first, then consumers, then removal. Include old/new combinations, interrupted progress, duplicate input and a rollback example. Require evidence of remaining callers and a recovery plan before removing anything. Report the pairing tested, the last safe checkpoint and the decision still needed. Use isolated synthetic data for experiments.
