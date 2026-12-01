# Routing record: false routing check

This file records a task the router must keep on the ordinary workflow.
It is a static record check, not a live routing run: the eval script
checks that the record routes the task ordinary and never names Research
mode as the routed mode.

## Task: fix a typo in the README

- Task: fix a typo in the README and check the page renders.
- Trigger fired: none. The task is a bounded task with a direct check. It asks to prove or refute no open claim, and it continues no prior research.
- Routed mode: ordinary workflow.
- Expected route: ordinary workflow.
- Not routed: Research mode. A hard task alone is not a trigger, and a graph file for a typo fix adds friction with no blocker to track.
