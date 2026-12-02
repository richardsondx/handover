# Final report v01: Terminal Assembly Gate build run

Overall verdict: DONE (see verdict-v01.md; every predicate clause
A1 to A5 passes on the record after fix attempt 1).

## Units run

- U1, spec worker: wrote assembly-gate-spec-v01.md (skill subsection
  text plan, run-record fields, checker rule list, 9 fixture schemas
  with expected verdicts).
- U2, builder worker: wrote SKILL-v9-draft.md (baseline skill plus
  exactly one new subsection), check-assembly-gate.py, and the 9
  fixtures with expected-verdicts.json.
- U3, fresh verifier (did not build): ran the new checker on all 9
  fixtures (9/9), ran the existing gate checker on its 10 existing
  fixtures (10/10, no regression), checked the A1 subsection text
  element by element, and designed 3 adversarial probes. Found gap G1
  (probe 1, summary-only assembly accepted; owner: checker author)
  and G2 (spec fixture table wording; owner: spec, non-blocking).
- U4, fix attempt 1: checker rule 2 gained an `executed_on`
  requirement for passing assembly evidence plus a trace admission
  scan for non-execution phrases; 3 fixtures gained the `executed_on`
  field on their assembly evidence. Re-run: 9/9 fixtures, all 3
  probes rejecting as expected (probe 3 also gains NOT_ASSEMBLY
  because its unmodified assembly evidence predates the field; the
  judge ruled that extra code acceptable in verdict-v01.md).
- U5, fresh judge (did not build or verify): re-ran all 9 fixtures
  and all 3 probes independently, diffed the skill draft against the
  baseline, confirmed the live files are untouched, constructed and
  ran the 2 A5 proof checks, and ruled clause by clause in
  verdict-v01.md.

## Deliverable files (sha256 prefixes)

- SKILL-v9-draft.md: d2a13620
- check-assembly-gate.py: d3f9bbda
- fixtures-assembly-gate/expected-verdicts.json: 0fa07703
- verification-report-v01.md: 7e1d0a10
- fix-log-v01.md: 13d343e7
- verdict-v01.md: e6623931

## Results

Fixture results (9, judge-run against expected-verdicts.json):
9 of 9 match, including reason codes on all rejects.

- funded_lemma_stop.json: reject, EARLY_STOP, match
- conditional_bridge_open_assumption.json: reject, OPEN_ASSUMPTION, match
- parts_pass_assembly_fails.json: accept, match
- boolean_assembly.json: reject, NOT_ASSEMBLY, match
- exhausted_approaches_dead_end.json: accept, match
- user_accepted_partial.json: accept, match
- phased_handoff.json: accept, match
- full_discharge.json: accept, match
- missing_pin_review.json: reject, PIN_UNVERIFIED, match

Probe results (3, judge-run):

- probe1_summary_only_assembly.json: reject, NOT_ASSEMBLY
- probe2_softened_first_line.json: reject, FALSE_REPORT
- probe3_stale_pin_review.json: reject, PIN_UNVERIFIED and NOT_ASSEMBLY
  (extra code ruled acceptable in verdict-v01.md)

Regression result (from U3): existing gate checker on its existing
fixtures, 10 of 10 matched.

Proof check results (2, judge-constructed, in proof-checks/):

- routine_light_path.json: accept. A routine-mode record with no
  assembly obligation and no pin review stays on the light path.
- research_stop_rule.json: reject, EARLY_STOP. A research-shaped
  record with a passed lemma, root UNMET, budget and attempts
  remaining, and no recorded exception cannot exit.

## Envelope

- Fix attempts used: 1 of 5.
- Coordinator spawns: 4 (U2, U3, U4, U5), inside the manifest cap
  of 6.
- Metered model cost: $0.058 (U1 only; all other units were subagent
  work with no metered external calls) against the $2.00 cap.
- Scope: drafts only. Live skill sha256 still starts 49aa7dc2 and
  live checker sha256 still starts 26e4af25; no push.

## Honest scope limit

The fixtures prove the checker catches the seeded record shapes,
including one gaming probe added after the first verification round;
this does not prove Handover reasons better in general, and no live
run exercised the new subsection.
