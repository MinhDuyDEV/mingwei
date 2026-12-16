## separate-before-serializing-shared-state

List mutable resources and their owners. Prefer distinct datasets, ports or immutable snapshots. Where sharing is unavoidable, define the atomic transition and recheck the state at that point.
