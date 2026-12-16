# Feature

Describe the smallest change a caller can observe. Write down one valid action, one rejection and the expected state after returning. Identify who owns the data, the existing entry point and any compatibility commitment. Separate missing product decisions from implementation details.

Plan one complete vertical path before optional variants. Preserve the existing behavior outside that path. Ask for the applicable brake before changing a public interface, data schema or gate. The Supervisor sets outcomes; assigned writers implement. Demonstrate the path from the caller, including an invalid input and any durable effects. Name the behavior deliberately left out.

Before splitting, sketch the blocking decision, independent flows, shared state and smallest useful division. Agree on the shape crossing each boundary, who produces it and how consumers observe errors. If a shared behavior needs to change, inventory callers before choosing whether it belongs in the common implementation or at one entry point. Do not broaden the assignment to unrelated callers.

Keep coupled changes with one integration owner. Distinct files alone do not guarantee independent work. If the proposed split cannot name separate observable results or would contend for the same service, stay sequential. When the user-visible behavior is new, identify an independent check and show that a plausible incomplete implementation would fail it.
