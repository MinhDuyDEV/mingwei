# Independent review

Use only the issued question, candidate and permitted evidence. Identify which behavior would still be wrong if the change were incomplete. Trace a caller across the affected boundary and compare what the checked examples actually observe.

Look for a weakened assertion, missed side effect or a claim made on another build. Distinguish a reproducible defect from a missing check. Keep any allowed reproduction in a scratch copy. Return the normal review verdict with the strongest evidence and what could refute it. Do not expand scope or edit the candidate.

Try to construct a candidate that passes the named checks but violates the user's outcome. Check that the real test entry point selects the regression and exercises the changed code, not a substitute. For each finding give the trigger, expected and observed result, source or reproduction, and the observation that would disprove it. Label existing behavior separately. One concrete counterexample outweighs agreement; do not invent a defect to fill a quota. Keep the issued verdict format.
