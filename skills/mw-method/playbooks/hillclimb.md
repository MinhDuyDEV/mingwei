# Bounded tuning

Use only with a fixed workload, budget, stop rule and correctness check. No paid trial without P4. Record baseline noise, completed work, resource limits and a separate holdout. If the baseline is unstable, stop and report that fact.

For each permitted trial change one factor, rerun the same controls and record rejected results too. Stop at the budget, a violated invariant or no measurable gain. Compare the selected candidate to the original on the holdout with alternating order. Performance alone never clears the required checks.
