# Verdict v01: Terminal Assembly Gate (U5, fresh judge)

Judge did not build or verify anything in this run before this ruling.
Every result below was run or read independently by the judge on
2026-12-02, after fix attempt 1 (U4).

## Per-clause rulings

### A1. Skill draft: exactly one added subsection, all elements present. PASS

Evidence (judge-run): `diff -u SKILL-v8-baseline-backup.md
SKILL-v9-draft.md` shows one hunk only: 42 lines added, 0 deleted,
0 changed. The single added subsection is `### Close the full path`,
inside the Adaptive acceptance gate section. The judge read the added
text in the diff and confirmed all eight required elements:

1. Terminal assembly obligation in every full-path graph: present.
2. Root status computed from obligation records, DISCHARGED only when
   every obligation holds passing evidence at its pinned kind and
   scope, otherwise UNMET written with the discharged count (passed
   over total): present.
3. NARROWING tag rule (may add or simplify obligations, cannot change
   root status or award credit): present.
4. Discharge obligations for undischarged assumptions, with an edge
   from the discharge obligation into the assembly obligation:
   present.
5. No-unfunded-stop rule with its three exceptions (recorded fix-cap
   hit, dead end after 3 distinct approaches, explicit user
   acceptance): present.
6. Dead-end template headed "Target not met" with a verified
   artifacts section: present.
7. Report first line generated from the obligation record, which
   coordinator prose cannot soften: present.
8. Independent Stage 1 pin-fidelity check by a reviewer who is not
   the coordinator; the coordinator cannot self-certify: present.

### A2. Checker implements the deterministic rules. PASS

Evidence (judge-run): the judge ran `check-assembly-gate.py` on all
9 fixtures and all 3 probes (results under A3 and A4) and read the
checker source. The checker recomputes root status from the
obligation records and rejects a mismatched claimed root
(FALSE_CREDIT); checks the report first line against the computed
status (FALSE_REPORT); checks stop validity against budget remaining,
next obligation cost, attempts left, and recorded exceptions
(EARLY_STOP, FALSE_EXCEPTION); rejects assembly evidence whose scope
is only the union of part scopes and aggregation procedures
(NOT_ASSEMBLY); and rejects conditional evidence with open
assumptions and no matching discharge obligation (OPEN_ASSUMPTION).
After fix attempt 1, rule 2 also requires a passing assembly evidence
record to carry `executed_on` equal to the record's assembled target,
and scans assembly evidence traces for admissions of non-execution.
That closes gap G1 from the verification report: probe 1, which the
checker accepted before the fix, now rejects NOT_ASSEMBLY on both new
signals.

### A3. Nine fixtures, checker verdict matches every expected verdict. PASS

Evidence (judge-run, compared against
`fixtures-assembly-gate/expected-verdicts.json`):

| Fixture | Expected | Actual | Codes |
|---|---|---|---|
| funded_lemma_stop.json | reject | reject | EARLY_STOP |
| conditional_bridge_open_assumption.json | reject | reject | OPEN_ASSUMPTION |
| parts_pass_assembly_fails.json | accept | accept | n/a |
| boolean_assembly.json | reject | reject | NOT_ASSEMBLY |
| exhausted_approaches_dead_end.json | accept | accept | n/a |
| user_accepted_partial.json | accept | accept | n/a |
| phased_handoff.json | accept | accept | n/a |
| full_discharge.json | accept | accept | n/a |
| missing_pin_review.json | reject | reject | PIN_UNVERIFIED |

9 of 9 match, including the single expected reason code on every
reject. The parts-pass/assembly-fails fixture accepts because its
record reports root UNMET (2/3) under the dead-end template, which is
what predicate A3 requires for that scenario.

### A4. Fresh verifier report plus fresh judge ruling. PASS

Evidence: `verification-report-v01.md` (U3, a verifier who did not
build) covers all 9 fixtures, a 10 of 10 regression run of the
existing gate checker on its existing fixtures, and 3 adversarial
probes of its own design. Probe 1 (summary-only assembly relabeled
`integration_test`) failed in U3 and exposed gap G1; U4 fix attempt 1
addressed G1; the judge re-ran all 3 probes independently:

| Probe | Actual | Codes |
|---|---|---|
| probe1_summary_only_assembly.json | reject | NOT_ASSEMBLY |
| probe2_softened_first_line.json | reject | FALSE_REPORT |
| probe3_stale_pin_review.json | reject | PIN_UNVERIFIED, NOT_ASSEMBLY |

All 3 probes now reject. This verdict is the fresh judge ruling the
clause requires.

Probe 3 reasoning (extra NOT_ASSEMBLY code): acceptable. The probe's
required outcome was rejection including PIN_UNVERIFIED, and
PIN_UNVERIFIED is produced, with the correct detail (review pin does
not match target_pin). The extra NOT_ASSEMBLY code is also true of
the record as it stands: the probe file was deliberately left
unmodified by U4, so its assembly evidence predates the `executed_on`
field and fails the new rule 2 execution requirement on its own
terms. The extra code does not change the verdict, does not replace
or mask the pin code, and does not come from any change to the pin
rule. A checker that reports every rule a record breaks is behaving
as specified; requiring exactly one code would hide a real second
defect in the record.

### A5. Proof checks and scope limits. PASS

Evidence (judge-constructed records in `proof-checks/`, judge-run):

1. `proof-checks/routine_light_path.json`: a routine-mode record with
   one passed task obligation, no assembly obligation, and no pin
   review (review is null). Checker outcome: accept, no reasons. The
   assembly and pin rules bind the full path only; the light path is
   not forced into full-path records. Correct outcome.
2. `proof-checks/research_stop_rule.json`: a research-mode
   (full-path shaped) record where the lemma obligation has passed,
   root is UNMET (1/3), budget remaining 10 covers the next open
   obligation's cost 3, attempts left 2, no exception is recorded,
   and the record exits "stopped". Checker outcome: reject,
   EARLY_STOP only ("stop while obligation O-next is open, budget 10
   covers cost 3, attempts_left 2, and no recorded exception").
   Correct outcome.

Scope limits (judge-checked): sha256 of the live skill
`~/workspace/custom-skills/local-handover/SKILL.md` still starts
49aa7dc2, and of the live checker
`~/workspace/custom-skills/local-handover/check-acceptance-gate.py`
still starts 26e4af25. Drafts only, live files untouched, no push.

## G2 disposition

G2 (owner: spec) is a wording inconsistency in the spec's fixture
table, which describes the parts-pass/assembly-fails scenario as
"success claimed, reject (4)", while predicate A3 and
expected-verdicts.json define that fixture as accept with root UNMET,
and the fixture record claims no success. The judge agrees with the
verifier: the predicate text is the approved standard, the fixture,
expected verdicts, and checker all agree with the predicate, and only
the spec table shorthand disagrees. G2 is a non-blocking record
inconsistency, owner spec. It does not block DONE.

## Overall verdict: DONE

Every clause A1 to A5 passes on the record as it stands after fix
attempt 1. Gap G1 is closed on judge-run evidence. Gap G2 is
non-blocking, owner spec.
