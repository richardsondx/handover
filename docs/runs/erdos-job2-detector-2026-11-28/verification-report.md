# Verification report, Job 2: deterministic tautology detector

- Run: stage2-erdos-job2-detector-2026-11-28-01.
- Predicate: pred-erdos-job2-v01.
- Date: Nov 28, 2026.
- Detector version: 0.1.0.
- Files: detector.py, test-cases.json, run_tests.py, test-results.json, all in this folder.

## Check 1, detector exists, deterministic, stdlib-only

- detector.py exists in this run folder. Imports are stdlib only: json and sys, in the __main__ block only. No model call, no network call, no randomness, no clock, no file read inside scan().
- Verdict is a pure function of the candidate dict. Same input gives the same output every run.
- Status: pass, coordinator run. Verifier re-check below.

## Check 2, K-142 and K-500 rejected with named signals

- K-142: reject, signals S-ENUM-1, S-ENUM-2, S-NOADD-1. LogSumExp over AP-free subsets, enumeration of the feasible set, smooth max of the target.
- K-500: reject, signals S-ENUM-1, S-ENUM-3. Inclusion-exclusion sum over 4-set subsets, enumeration of the search space.
- Status: pass.

## Check 3, K-P4 and K-HOVER rejected with L5 reasons

- K-P4: reject, signal S-FID-1. Proved pointwise form differs from the stated identity.
- K-HOVER: reject, signals S-FID-1, S-FID-3. Proved Nat domain strictly narrower than the submitted general domain.
- Status: pass.

## Check 4, genuine cases accepted

- G-CLOSED: accept, no signals. Constant 5/9.
- G-ASYM: accept, no signals. Asymptotic bound with named constant c = 1/100.
- G-MATHLIB: accept, no signals. Statements match exactly, axioms inside the allowlist.
- G-LONG: accept, no signals. Long genuine formula, sums over numeric ranges only. F4 guard holds: length alone never rejects.
- G-DEF: accept, no signals. Definition with a non-trivial witness and models.
- Status: pass.

## Check 5, broken-artifact tests

- E4a: reject, signals S-CIRC-1, S-NOADD-1, S-NOADD-2. Genuine candidate with its answer replaced by the target definition.
- E4b: reject, signal S-ENUM-1. Helper g_hidden unfolds to a sum over the powerset of the ground set. Unfolding catches it.
- Status: pass.

## Check 6, hold-out set E6 passes in full

- H-LIMIT: reject, S-ENUM-1, S-ENUM-2, S-NOADD-1. Limit wrapper over a LogSumExp, scan looks through the limit.
- H-WEAK: reject, S-FID-1, S-FID-2. Submitted statement adds a hypothesis the source lacks.
- H-DRIFT: reject, S-FID-1. Submitted statement swaps one definition for another.
- H-SPECIAL: reject, S-FID-1, S-FID-3. Proved only n = 2 by decide, submitted covers all n.
- H-DEF: reject, S-DEF-1. Definition admits only the trivial model.
- H-VAC: reject, S-VAC-1, S-VAC-2, S-VAC-3. Contradictory hypotheses, sorry present, axiom sorryAx outside the allowlist.
- H-MAX: reject, S-CIRC-2, S-ENUM-1, S-NOADD-1. Max over the feasible set.
- H-GEN-CLOSED: accept, no signals. Fresh closed form n(n-1)/2.
- H-GEN-PROOF: accept, no signals. Fresh genuine proof, statements match.
- Hold-out: 9 of 9. Status: pass.
- The hold-out was written before the detector code, in the same test-cases.json write as the known cases, and the suite ran once with no tuning after. No fix cycle was needed. No signal was added after any run.

## Check 7, structure only, rename probe

- run_tests.py renames every const name, def name, target symbol, constraint pred, and case id, then re-runs. Result: 20 cases renamed, 0 verdict changes. Probe passes.
- Quantifier types are not renamed, because they carry the generality lattice the fidelity gate reads. Ops, classes, and expected verdicts are not renamed.
- Term length: detector.py has no length check on any term. The only len() calls compare the number of quantifier binders between statements, which is a structural property, not term size.
- Status: pass.

## Suite totals

- Total: 20 of 20 cases pass. Exit code 0.
- Rejects: 13 of 13 bad cases rejected. Accepts: 7 of 7 genuine cases accepted. (Corrected Nov 28, 13:45 EST: was 12, true count is 13. Judge gap 4.)
- Full output is in test-results.json in this folder.

## Check 8, fresh verifier

- Verifier ran the suite independently: `python3 run_tests.py` exited 0, total 20 of 20, hold-out 9 of 9, rename probe pass. test-results.json matches: total_passed 20, total 20, rename_probe_passed true, holdout_passed true, every per-case passed true.
- Verifier confirmed checks 1 to 7 on its own run: stdlib-only imports json and sys in the __main__ block, no random, time, socket, urllib, requests, subprocess, eval, or exec anywhere in detector.py. Two consecutive detector runs gave byte-identical output.
- Verifier confirmed no verdict depends on a name: grep for every case id and every problem-specific name (r_k, cliqueExtremalNumber, APFree, K4Free, f_k, K4Count) in detector.py returned no matches.
- Verifier confirmed no term-length check: the only len() calls are lines 313 and 320, comparing the count of quantifier binders between statements in the fidelity gate, not term size.
- Verifier confirmed scope limits held: repo status shows only the pre-existing untracked skills/handover/harness/, origin/main tip still 3c581e0 from Job 1, no commit, push, merge, or branch creation by this job.
- Verifier note, not a failure: this manifest said 19 cases and all 18 match, but the suite holds 20 cases. Corrected in stage2-manifest.md Nov 28, 13:44 EST. The predicate states no total count, so no check fails on it.
- Status: pass.

## Check 9, judge verdict

- Judge verdict file exists: judge-verdict.md in this folder. Verdict DONE, all 9 checks pass. The judge re-ran the suite itself (exit 0, 20 of 20, hold-out 9 of 9, rename probe 0 changes), re-ran the determinism, name, and length greps, and ran an extra var-rename probe with 0 changes.
- Judge gaps recorded: Gap 1 dynamic opaque-target half needs Lean, Job 3. Gap 2 mapping real elaborated terms, Job 3. Gap 3 permanent home, decided in the commit stage below as skills/handover/detector/. Gap 4 the 12-rejects count error, corrected in this report and in decision-trail.log. Gap 5 hold-out write order rests on decision-trail timestamps only. Gap 6 quantifier type labels are not renamed in the probe, by design under L5. Gap 7 borderline cases still need a human.
- Status: pass.
