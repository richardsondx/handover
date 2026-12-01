# Routing record: build ticket stays ordinary

This file records a task the router must keep on the ordinary workflow.
It is a static record check, not a live routing run: the eval script
checks that the record routes the task ordinary and never names Research
mode as the routed mode.

## Task: get lake build passing for theorem uniform_mass_gap

- Task: Get lake build passing for theorem uniform_mass_gap in YangMills/Gap.lean without adding new axioms; reuse the Wilson transfer lemmas from YangMills/Transfer.lean.
- Trigger fired: none. The task is phrased as implementation work: fix the build for a named theorem, reusing named lemmas. It asks to prove or refute no open claim, it continues no prior research, and no cross-run research graph exists for the target.
- Routed mode: ordinary workflow.
- Expected route: ordinary workflow.
- Not routed: Research mode. A build ticket is implementation work, not an open claim to prove or refute, and none of the three router triggers fires.
