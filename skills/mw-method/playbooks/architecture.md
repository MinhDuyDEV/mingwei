# Architecture decision

Start from the invariant that the existing design cannot maintain cheaply. Draw the ownership boundary in words: caller, authoritative state, writers, readers and observable failures. Compare the unchanged system, the smallest repair and one different design.

For each option identify a failure mode, compatibility risk, operational cost and undo path. Prefer the smallest option meeting the verified constraints. State what observation would reverse the choice and how to collect it. Return a decision, not a new implementation assignment. Public contracts and cross-repository sequencing remain with the authorized assigner.
