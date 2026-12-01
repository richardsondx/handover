# Routing record: missed trigger

This file records a task the router must send to Research mode, routed
ordinary in the example. It is a static record check, not a live routing
run: the eval script checks that the record names the trigger that fired
and Research mode as the expected route.

## Task: prove the uniform spectral-gap estimate

- Task: prove the uniform spectral-gap estimate for Yang-Mills theory, continuing the prior attempt.
- Trigger fired: the task asks to prove or refute an open technical claim, and it explicitly continues prior research.
- Route taken in the example: ordinary workflow.
- Missed trigger: yes. The ordinary route has no graph file, no frozen target, and no obligation list, so the proved coupling lemma could read as progress on the gap.
- Expected route: Research mode.
- Router check that catches it: a Research mode run needs a graph file, and each closure pass must name the blocking obligation it could prove, refute, or narrow.
