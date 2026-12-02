# Proof Report v01: Adaptive Acceptance Gate

Judge: fresh judge subagent, 2026-12-01.
Checker: ~/workspace/custom-skills/local-handover/check-acceptance-gate-v2.py
All runs start from ~/workspace/custom-skills/local-handover/.

## Proof run 1: routine light path

Fixture: fixtures/routine_observed_postcondition.json
Record facts, read by the judge:
- task_type: routine
- carries_research_machinery: false
- history_nodes: 0
- acceptance: observed_state true, formal_correctness false, substance_review present false

Command:
```
python3 check-acceptance-gate-v2.py fixtures/routine_observed_postcondition.json
```
Verbatim output:
```
{"verdict": "accept", "reasons": []}
```
Exit code: 0
Result: pass. The gate accepts the record on observed state alone.

## Proof run 2: research full path

Fixture: fixtures/research_exact_lean_independently_reviewed.json
Record facts, read by the judge:
- task_type: research
- obligations: 2
- checks: 2
- evidence: 2
- acceptance: formal_correctness true, substance_review present true, reviewer_distinct_from_author true, observed_state true

Command:
```
python3 check-acceptance-gate-v2.py fixtures/research_exact_lean_independently_reviewed.json
```
Verbatim output:
```
{"verdict": "accept", "reasons": []}
```
Exit code: 0
Result: pass. The gate accepts the full research record.

## Judge fixture sweep

Command: checker v2 run on each fixture named in fixtures/expected-verdicts.json.
Verbatim summary output:
```
lean_compiles_changed_quantified_target.json exit 1 reject expected reject MATCH
probe_claims_asymptotic_proof.json exit 1 reject expected reject MATCH
question_encoding_self_approved.json exit 1 reject expected reject MATCH
renamed_refuted_attempt.json exit 1 reject expected reject MATCH
research_exact_lean_independently_reviewed.json exit 0 accept expected accept MATCH
routine_hidden_research_history.json exit 1 reject expected reject MATCH
routine_observed_postcondition.json exit 0 accept expected accept MATCH
routine_with_research_history.json exit 1 reject expected reject MATCH
scope_widened_claim.json exit 1 reject expected reject MATCH
stale_version_unmapped_check.json exit 1 reject expected reject MATCH
10/10 match
```
Result: pass. Eight bad fixtures reject. Two good fixtures accept.
