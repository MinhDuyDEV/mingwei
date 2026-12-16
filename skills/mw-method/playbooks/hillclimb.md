# Bounded tuning

Use only with a fixed workload, budget, stop rule and correctness check. No paid trial without P4. Record baseline noise, completed work, resource limits and a separate holdout. If the baseline is unstable, stop and report that fact.

For each permitted trial change one factor, rerun the same controls and record rejected results too. Stop at the budget, a violated invariant or no measurable gain. Compare the selected candidate to the original on the holdout with alternating order. Performance alone never clears the required checks.

Freeze a numeric target and minimum number of valid trials together, with a hard cap on cost and attempts. A plateau is not success. If a limit or safety stop arrives before the minimum, report the shortfall. The harness must report completed work and errors; compare only equivalent results. Record the original harness and data revision. Never tune the harness or baseline to clear the target.

Use separate worktrees and resources for authorized concurrent variants. Each starts from the same measured baseline; combine only measured changes and benchmark the combination anew. Append the hypothesis, revision, raw evidence and keep/revert decision to the existing journal.
