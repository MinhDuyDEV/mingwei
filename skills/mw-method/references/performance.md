# Performance

Define the workload, unit, success condition and acceptable error rate first. Keep data, resources and concurrency fixed. Verify equal output and completed work before comparing time.

Warm up both versions, alternate paired runs and retain failures. Report sample count, typical time, spread and slow requests. If the difference is within noise or one version does less work, do not claim a speedup. Stop if measuring would need live traffic or unapproved cost.

Use a profile to explain what limits the result and why the target is plausible. Consider, in order: eliminate unnecessary work, avoid repetition, shrink the workload without changing results, defer nonessential work, overlap waiting, parallelize independent operations, then reduce unit cost. Do not move work outside the measured interval and call it eliminated.

Test one change at a time. Record the limiting resource, completed operations, errors, paired medians, range and evidence location. If several rounds are needed, agree on a bounded tuning plan before continuing.
