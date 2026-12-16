## Before claiming a speedup

- Freeze the workload, build, harness, environment, correctness limit and decision threshold before comparing. Record input and harness revisions, warmup, cache state, concurrency, time unit and resource limits. Changing the measuring stick starts a new comparison, never a retroactive win.
- Identify the limiting resource from a profile. How much real work reaches it? If it vanished entirely, could the requested improvement follow? Check that the measured interval includes completion, not just scheduling.
- Count submitted, completed, failed and skipped units from the runner itself. Equal requests are not equal work if one variant drops results. Missing counts or unequal correctness mean no performance verdict.
- For repeated measurements aim for at least five paired observations, alternating order and reversing the starting arm across batches. Retain raw samples, failures, median, spread and tail. Respect the authorized budget. If the planned minimum cannot be met, report preliminary observations only.
- In the existing journal, append one row per attempt: run, revision, hypothesis, workload, errors, metric, range, evidence, keep/revert and reason. A correction references the earlier row. Separate writers keep separate logs.
- Confirm a selected variant against the original on unseen data. Distinguish a local microbenchmark improvement from a user-visible one. Keep required correctness checks even if timing improves.
