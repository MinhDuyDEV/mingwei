# Bug fix

Name the violated rule from the user's perspective. Trace one failing input through the actual entry point to the first unexpected value. Replace only unavailable dependencies, not the code you suspect. If the entry point is inaccessible, state exactly which smaller boundary you can test.

Hold inputs constant. Reproduce on the base, fix the cause, then check the reported case, a working neighbor and an invalid input. Use `mw verify --fails-at <base>` for the regression. Read the failure: missing dependencies, skipped tests or a different error do not reproduce the bug. If the base passes, revisit the premise before editing further.
