# Verifiable stages

Start with the final outcome. For each stage name the evidence it consumes, the owner of each mutable resource, one result that can be checked independently and the stopping condition. Order producers before dependent consumers. Include the integrated check explicitly.

Keep dependent steps sequential. Separate writers only where data, ports and worktrees permit it. Record the smallest useful first stage, the decision needed for the next and a rollback point. Use existing goals, lanes and scopes only. A roadmap does not authorize new goals, remote branches or delivery.
