# Asynchronous state

Name the operation that owns the visible state. Control completion order rather than sleeping. Start two operations, change the input between completions and deliver the older result both first and last. Include a repeated key and a duplicate completion. Replay an old completion after ownership or round changes. Check that one operation causes at most one durable effect and that stale events cannot restart stopped work.

Check what is visible at each transition, not just after the queue drains. Compare durable state and write counts after reload. Report the shortest failing sequence. If the harness cannot control timing, distinguish an observed failure from a guarantee about ordering.
