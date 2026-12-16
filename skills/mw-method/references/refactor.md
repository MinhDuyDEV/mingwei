# Refactor

Before editing, run tests against the starting implementation. Record a caller's observations: return values, errors, partial updates and ordered side effects. Preserve unusual behavior unless the brief changes it.

Replay the same inputs on the candidate. Check that an intentional change to one sensitive effect in a disposable copy makes the test fail. A harmless internal rename should pass. Keep a focused example rather than a second implementation when it protects the same behavior. Report any unexplained difference before continuing.
