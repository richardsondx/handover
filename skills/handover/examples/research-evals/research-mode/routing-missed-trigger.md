# Routing record: missed trigger

This file records a task where a trigger fires as a suggestion the router
must record and ask about at Stage 1, but the example routes ordinary
without recording the suggestion or asking. It is a static record check,
not a live routing run: the eval script checks that the record names the
trigger that fired and the expected router behaviour under explicit opt-in.

## Task: prove the uniform spectral-gap estimate

- Task: prove the uniform spectral-gap estimate for Yang-Mills theory, continuing the prior attempt.
- Trigger fired: the task asks to prove or refute an open technical claim, and it explicitly continues prior research.
- Route taken in the example: ordinary workflow.
- Missed trigger: yes. The ordinary route has no graph file, no frozen target, and no obligation list, so the proved coupling lemma could read as progress on the gap. The router also never recorded the suggestion or asked about it at Stage 1.
- Expected router behaviour: record the prove-or-refute suggestion and ask about it at Stage 1; Research mode starts only on explicit selection.
- Router check that catches it: the record must name the suggestion and the Stage 1 question. A Research mode run needs a graph file, and each closure pass must name the blocking obligation it could prove, refute, or narrow.
