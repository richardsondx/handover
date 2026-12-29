# Research progress check

Default for open research, including work resumed from a different tool. Use one project-owned, versioned history per target and scope across Heureka, Gedanken, Apex Prion and Handover. Never reset at an agent or tool change. Keep historical benchmarks and their scoring frozen.

## Before choosing work

Read the latest committed history and compare the head to the last handoff. Pin the original statement, quantifiers, regime, limit order, units and best established result. Trace equivalent statements and each open premise through earlier names. Reuse canonical route and burden IDs even when the proposed technique changes. A fresh reviewer must check semantic matches. Software compares IDs and declared dependencies only.

Run these commands from the tool checkout with paths in the research project. Use init once for a new scope, with a base file such as {"target":"uniform loss","scope":"all states, fixed physical time","initial":"lower 0"}. Use open for a yes/no target. Keep the former history when the objective changes.

    python3 scripts/progress_guard.py init HISTORY BASE.json
    python3 scripts/progress_guard.py status HISTORY
    python3 scripts/progress_guard.py preflight HISTORY ROUTE BURDEN

Stop on failure. Do not allocate more passes to a retired route. An independent new input or correction needs a distinct cited source and fresh review before reopening. Record the verified input as a lemma or a reviewed unsuccessful retry as unchanged on the retired route with reopen set to {"reason":"independent-input","source":"source:paper#lemma2"} or use correction. Use its citation in dependencies. Choose the genuinely changed follow-up step with its own canonical burden. A name change, larger sample quota or new agent is insufficient.

## After a result

Substitute established inputs into the original claim. State precisely what follows today that was unavailable before. Preserve unresolved assumptions and the strongest rival. A fresh reviewer should independently reconstruct the result under identical quantifiers, attempt a counterexample and check the supporting sources. Without agreement, record unchanged and keep the candidate uncredited.

For example, save a claim object with these fields, replacing the parent with the current head and the citation with a real immutable source.

    {
      "parent":"HEAD", "author":"A", "route":"local-projection",
      "burden":"uniform-recovery", "kind":"lemma",
      "before":"lower 0", "after":"lower 0",
      "evidence":"commit/path#result",
      "substitution":"The projection identity holds. Uniform recovery remains open.",
      "dependencies":{"result":["projection"],"projection":"source:commit/path#proof"},
      "reopen":null
    }

Every premise must reach an independent source. Disallow circular dependencies, including any consequence known only from the target. The reviewer must check the actual citation and derivation. For an initial stop, use kind unchanged, empty dependencies and null review. A refutation eliminates a scoped mechanism. A lemma or reduction records a verified intermediate result. For a reduction require a demonstrated cheaper proof burden in fixed units. These leave the baseline unchanged. Only bound (strict rational improvement, same upper or lower direction) and target (open to proved or disproved) change it. Track a separate quantitative component when recording partial improvements.

    python3 scripts/progress_guard.py digest CLAIM.json
    python3 scripts/progress_guard.py append HISTORY ENTRY.json
    python3 scripts/progress_guard.py status HISTORY

ENTRY.json contains claim (the full object above) and review. A review has fields claim (the digest), reviewer (distinct identity), challenge (specific attempted falsifier and result) and finding (agreed kind). Every recorded attempt retires its route and burden for that input. Commit the history with sources, open obligations, review evidence and head. Check the chain against the prior trusted revision on resume. A hash binds content. It cannot authenticate reviewers, detect every paraphrase, validate citations, authorize a launch or prove mathematics. Never convert this record into a proof certificate.

Run python3 scripts/progress_regression.py to test the installed checker. Keep synchronized copies of these files identical across tools.
