# Running application

Use the repository's existing journey runner. Choose one observable outcome, a working neighbor and a useful negative case. Record the action, expected result and durable effect, not just a screenshot or request status.

- Before running: identify the isolated stack, seed and endpoint. Compare the build reported by the serving process with the expected commit. A clean checkout is not evidence of what is serving traffic.
- On the goal branch after integration, run the required check with `mw verify --kind runtime -- <command>`. Keep build identity, environment, case counts, skips and actual results in its output. Missing prerequisites, a wrong build or no executed cases mean unverified. A completed check with the wrong outcome is a failure.
- For a regression, compare the same operation on a known faulty build and a fixed build. A harness that accepts both has not established the fix. Never point a test at shared production data.
- Reopen or reload before checking durable state. On retries count writes as well as final values. Clean up only resources created for this run. Note remaining gaps in the handback.
