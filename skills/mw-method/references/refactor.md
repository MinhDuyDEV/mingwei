# Refactor

Before editing, run tests against the starting implementation. Record a caller's observations: return values, errors, partial updates and ordered side effects. Preserve unusual behavior unless the brief changes it.

Replay the same inputs on the candidate. Check that an intentional change to one sensitive effect in a disposable copy makes the test fail. A harmless internal rename should pass. Keep a focused example rather than a second implementation when it protects the same behavior. Report any unexplained difference before continuing.

Name the reading cost to remove: duplicate decisions, indirection or state split between owners. Delete unnecessary work before moving responsibilities, then remove obsolete paths. Search strings, registration, configuration and documentation as well as typed callers. Migrate controlled callers together; preserve external promises and rollback obligations.

Compare the old and new paths from the caller's perspective. If the claim was simpler ownership but a reader still needs all the old concepts plus a new layer, discard your own experiment rather than selling churn as improvement. A requested behavior change needs a separate decision, not a new expected value in a preservation test.
