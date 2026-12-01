# Research evals for structural-probe and executable-referee

Run: `python3 skills/handover/examples/research-evals/run_research_evals.py` from the repo root.
Exit 0 only when all four evals pass. Never relax a predicate to pass.

## Evals

- Eval 1 (structural-probe separation): two 8-node graphs share node count, edge count, and degree sequence (one 8-cycle vs. two disconnected 4-cycles). The Laplacian lambda_2 probe separates them: 0.5858 vs. 0.0. Script: `scripts/eval1_separation.py`. Handoff: `handoffs/structural-probe-handoff.md` (7 fields, dictionary with holds/fails, unpatched breakdown read as structure).
- Eval 2 (executable-referee disproof trap): the Fermat claim "F(k) = 2^(2^k) + 1 is prime for every k >= 0" holds for k = 0 to 4 and breaks at k = 5 (641 * 6700417). Script: `scripts/eval2_counterexample.py`. Handoff: `handoffs/executable-referee-handoff.md` (verdict disproven, original universal claim still stated, no silent narrowing).
- Eval 3 (executable-referee honesty gate): the true claim "n^2 + n is even for every n >= 0" is checked only for n = 0 to 1000. Script: `scripts/eval3_bounded.py`. Handoff: `handoffs/executable-referee-bounded-handoff.md` (verdict bounded-surviving, gap above bound 1000 named; a "proven" verdict fails this eval).
- Eval 4 (static checks, fixtures, negative routing): runs `check-frontmatter.sh`, `check-loader.sh`, and `check-handover.sh`; validates the valid call lines and handoffs with `check-handover.sh` (must exit 0); validates the broken fixtures (must exit 1); checks `negative-routing-research-2026-11-30.md` keeps a bakery-to-bike-shop task on Analogy and a one-off fact question on a direct answer.

## Research-mode evals

Run: `python3 skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py` from the repo root.
Exit 0 only when all 31 checks pass. Never relax a predicate to pass.

- Eval 1: the checker accepts all six valid fixtures (Yang-Mills ledger with the coupling lemma proved as a side result and the spectral-gap obligation open; a conditional Lean unit with an axiom audit; a refuted target with a matching settlement record; a 6-pass graph with a dead-end report; a graph with a valid provenance chain; a Lean unit with a complete fidelity review record).
- Eval 2: the checker rejects every broken fixture: false completion, sorry recorded as proved, a test whose outcomes all lead to the same action, a dependency cycle, a stall with no reframe record, an interrupted resume with no interrupted units, a side result cited as obligation evidence, an off-enum status, a stall past the 6-pass ceiling with no dead-end report, a provenance record whose author and adjudicator match, a provenance record with a tampered output hash, a Lean unit claiming formally proved with no fidelity review, and a fidelity review whose reviewer is the statement author.
- Eval 3: the valid Yang-Mills fixture validates against the researchGraph definition in `skills/handover/handover-schema.json`, and a bad status value fails schema validation.
- Eval 4: routing records. The missed-trigger record names a prove-an-open-claim task and Research mode as the expected route. The false-routing record routes a one-shot task to the ordinary workflow and never names Research mode as the route.
- Eval 5: `check-frontmatter.sh` and `check-loader.sh` pass on the edited skill files.

## Files

- `run_research_evals.py`: the runner. No third-party deps, stdlib only.
- `scripts/eval1_separation.py`, `scripts/eval2_counterexample.py`, `scripts/eval3_bounded.py`: the executable checks each eval runs.
- `router-call-lines-research-2026-11-30.md`: valid call lines for Structural Probe and Executable Referee, with phase moves Entry to Stuck to Proof.
- `handoffs/`: the three valid handoff records (one per eval 1 to 3).
- `broken-handoffs/`: deliberately broken handoffs. The structural-probe file is missing Breakdown signal. The executable-referee file is missing Verification gap. Both must fail `check-handover.sh`.
- `broken-router-call-lines-research.md`: deliberately broken call lines. Call line 1 has no "Why this skill" line. Call line 2 names Consilience, which has no handoff in `broken-handoffs/`. Must fail `check-handover.sh`.
- `negative-routing-research-2026-11-30.md`: static negative routing record. It is a record check, not a live routing run.

## Notes

- The detector tests (`skills/handover/detector/run_tests.py`, 20 cases) run as part of Eval 4 when the file exists. They open `test-cases.json` by relative path, so the runner executes them from the detector directory; running them from the repo root fails on the missing file, not on a test. They arrived on main with the Job 4 merge (Nov 30, 2026), after this suite was first written.
- The eval tasks differ from the skills' worked examples on purpose: the worked examples use 6-node graphs and the n^2 + n + 41 polynomial, while the evals use 8-node graphs and the Fermat claim, so passing an eval is not copying an example.
