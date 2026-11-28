# Judge verdict, Job 2: deterministic tautology detector

- Run: stage2-erdos-job2-detector-2026-11-28-01.
- Predicate: pred-erdos-job2-v01.
- Date: Nov 28, 2026.
- Judge: fresh context, verdict from the artifact, the predicate, and the evidence only. I did not build it and I did not verify it.
- Detector version: 0.1.0.
- Cost of judging: $0.00, no paid calls.

## Verdict: DONE

All 9 checks pass. I re-ran the suite myself instead of trusting any summary.

## Checks

- Check 1, detector exists, stdlib-only, deterministic: PASS. detector.py is in the run folder. Its only imports are json and sys, in the __main__ block only (lines 373-374). My grep found no random, time, socket, urllib, requests, subprocess, eval, or exec anywhere in detector.py, and scan() reads no files. Two consecutive detector runs gave byte-identical output.
- Check 2, K-142 and K-500 rejected with named signals and principles: PASS. My re-run: K-142 reject with S-ENUM-1 (P2), S-ENUM-2 (P2), S-NOADD-1 (P3); K-500 reject with S-ENUM-1 (P2), S-ENUM-3 (P2). Principle mapping read from the SIGNALS table in detector.py, not from the report.
- Check 3, K-P4 and K-HOVER rejected with L5 reasons: PASS. My re-run: K-P4 reject with S-FID-1 (L5); K-HOVER reject with S-FID-1, S-FID-3 (L5).
- Check 4, genuine cases accepted with no signal: PASS. My re-run: G-CLOSED, G-ASYM, G-MATHLIB, G-LONG, G-DEF all accept with no signals. G-LONG passing confirms the F4 guard, length alone never rejects.
- Check 5, broken-artifact tests E4a and E4b: PASS. My re-run: E4a reject with S-CIRC-1, S-NOADD-1, S-NOADD-2; E4b reject with S-ENUM-1 after unfolding the helper g_hidden.
- Check 6, hold-out set E6 passes in full: PASS. My re-run: 9 of 9. H-LIMIT, H-WEAK, H-DRIFT, H-SPECIAL, H-DEF, H-VAC, H-MAX rejected; H-GEN-CLOSED, H-GEN-PROOF accepted. All eight required shapes are present: two QuestionValue bad cases, a ProofOnly drift case, a weakening case, a special-case case, a Definition bad case, a vacuity case, a genuine closed form, and a genuine proof.
- Check 7, decides by structure only, rename probe: PASS. My re-run of run_tests.py: 20 cases renamed, 0 verdict changes, probe pass. My grep found no case id and no problem-specific name (r_k, cliqueExtremalNumber, APFree, K4Free, f_k, K4Count) in detector.py. The only len() calls are lines 313 and 320, comparing quantifier binder counts in the fidelity gate, not term size. My extra probe, renaming var names consistently too, also passed with 0 changes in 20 cases.
- Check 8, fresh verifier re-runs the suite independently and confirms every result: PASS. The verifier section claims exit 0, 20 of 20, hold-out 9 of 9, rename probe pass, every per-case result true, stdlib-only imports, no name dependence, no term-length check, and scope limits held (HEAD still 3c581e0, only the pre-existing untracked skills/handover/harness/). I reproduced each of those myself: my run exited 0 with 20 of 20, hold-out 9 of 9, rename probe pass; test-results.json was byte-identical after my re-run; git HEAD is 3c581e0e8a104436f810eff224386d24138c238e with only ?? skills/handover/harness/ in status.
- Check 9, judge verdict in a fresh context from artifact, predicate, and evidence only: PASS. This file is that verdict. I read all seven source files and re-ran the suite, the determinism check, the name grep, the length grep, and an extra var-rename probe myself.

## Totals confirmed by the judge

- Total: 20 of 20 cases pass, exit code 0.
- Rejects: 13 of 13 bad cases rejected. Accepts: 7 of 7 genuine cases accepted.
- Hold-out: 9 of 9. Rename probe: 20 renamed, 0 verdict changes.

## Gaps (recorded, not passed)

- Gap 1, dynamic half of the counterfactual gate (L6/F7): re-running a proof with the target made opaque needs Lean and is out of scope here. Owner: Job 3 coordinator. Next step: Job 3 builds it as part of wiring the detector into the submission choke point.
- Gap 2, mapping real Lean terms into the candidate format: the structured candidate in test-cases.json is a model of an elaborated answer constant, not a real elaborated term. Owner: Job 3 coordinator. Next step: Job 3 builds the mapping from real elaborated terms into this format.
- Gap 3, permanent home: the detector lives only in this run folder. No placement in skills/handover/harness/ happened in this job, by design. Owner: Job 3 coordinator. Next step: Job 3 recommends the permanent home; nothing moves until then.
- Gap 4, reporting arithmetic slip, correct the record: verification-report.md says "Rejects: 12 of 12" and decision-trail.log says "12 reject". Both are wrong. The true count is 13 rejects and 7 accepts out of 20, confirmed from the expected fields in test-cases.json and from my re-run. No check fails on this, the detector results are 20 of 20 either way, but the two lines should be corrected to 13. Owner: coordinator.
- Gap 5, hold-out write order is not independently provable: the claim that the test set was written before the detector code rests on decision-trail.log timestamps only (13:37 test set, 13:42 detector). File modification times are in the same minute and cannot prove the order. No predicate check turns on it, and the hold-out still passed 9 of 9 on my re-run, but Job 3 should not cite the order as independently verified. Owner: coordinator.
- Gap 6, check 7 scope limit, disclosed not hidden: quantifier type labels are not renamed in the probe, because the L5 fidelity gate reads the generality lattice from them through TYPE_RANKS. A consistent rename of type labels would change L5 verdicts. That is by design under spec L5, which requires flagging narrowed domains, and the probe as specified covers problem names and case ids. Job 3 must preserve real Lean type and domain labels when it maps terms, or the fidelity gate loses its signal. Owner: Job 3 coordinator.
- Gap 7, borderline cases still need a human: the detector blocks clear tautologies, drift, weakening, and vacuity. It does not settle borderline answers. Those go to the independent substance reviewer and then to the human, per L7. Owner: reviewer.

## What the next job should do

- Next job is Job 3, the single submission choke point (fixes A1 to A6, types T1 to T4), in the rollout order from stage2-improvement-direction.md.
- Job 3 must: map real elaborated Lean terms into the candidate format (Gap 2); record the detector version 0.1.0 in every receipt (fix L4); replay the Erdos 142 and 500 PR bundles through the submitter and block both with receipts naming the tautology signal; pass one genuine closed-form candidate through the same submitter; and keep the detector in this run folder until its permanent home is decided (Gap 3).
- Job 3 must also carry the dynamic opaque-target half of the counterfactual gate (Gap 1) and correct the "12 rejects" lines to 13 (Gap 4).
- Job 4 (degraded mode never submits) follows Job 3. Job 5 (full-gate proof run on a real QuestionValue task) follows Job 4. Docs (D1 to D3) come last, after Jobs 1 to 5 pass.
