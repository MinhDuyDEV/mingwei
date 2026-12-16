# Bug fix

Name the violated rule from the user's perspective. Trace one failing input through the actual entry point to the first unexpected value. Replace only unavailable dependencies, not the code you suspect. If the entry point is inaccessible, state exactly which smaller boundary you can test.

Hold inputs constant. Reproduce on the base, fix the cause, then check the reported case, a working neighbor and an invalid input. Use `mw verify --kind test --fails-at <full-base-sha> -- <test>` for the regression. Identify the first failing assertion, input, expected and actual values in the base log. Missing dependencies, skipped tests or another failure do not reproduce the bug. When checking the test itself, restore just the defect in a disposable copy and confirm it through the real entry point, including any child process. A harmless change should stay green. If the base passes, revisit the premise before editing further.

Before choosing the fix, list competing causes and pick a probe whose outcomes separate the most alternatives. Confirm the mechanism: explain why this input reaches the unexpected branch and why a working neighbor does not. Remove only your own discarded experiment before testing another idea. Two attempts failing at the same boundary call for rechecking both setup and the shared premise, not another patch.

When practical, commit a focused reproduction before the change, then make the smallest repair at the first broken boundary. Keep the assigned base fixed for proof. If the report concerns the running product, a lower-level test supplements the real operation; it does not replace it. Preserve the exact before/after observation and any uncovered paths.
