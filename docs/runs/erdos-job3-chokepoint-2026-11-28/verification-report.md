# Independent verification report, Job 3: single submission choke point

- Predicate: pred-erdos-job3-v01 (12 checks; check 12 is the judge, not this verifier).
- Run folder: `workspace/handover-erdos-job3-chokepoint-2026-11-28/`.
- Verifier: independent subagent, fresh context. No code, bundle, or test file was modified. The only file written by this verification is this report. Cost $0: no paid calls.
- Date: Nov 28, 2026.
- Result: **10 of 11 checks PASS, 1 FAIL (check 9, narrow and literal — see below).** Three gaps recorded (V-1 material, V-2 and V-3 minor).

## Method

Read, in order: `stage1-package.md`, `stage2-manifest.md`, `submitter.py`, `lean_map.py`, `f7.py`, `run_tests.py`, `README.md`, `test-results.json`, `stage2-improvement-direction.md` (spec source), and Job 2 `test-cases.json`. Then re-ran the suite myself and re-ran the mapper, the detector, the F7 runner, the type probes, the import grep, and the read-only git checks myself, with independent scripts — not by trusting the suite's summaries. All commands below were run by the verifier.

---

## Check 1 — Single entry, stdlib-only, no network: PASS

- Re-ran the suite: `cd ~/workspace/handover-erdos-job3-chokepoint-2026-11-28 && python3 run_tests.py`. Exit code 0, output ends `total: 29/29 tests pass`.
- `test-results.json` sha256 before the re-run and after it: `88c3b1f65533971645c8ac02f16be9f6f009ec403119199eb9c901c30ddb1898` — byte-identical. The claimed 29/29 is reproduced, not merely asserted.
- Import lines found by the verifier's own grep (`grep -n -E '^\s*(import|from)\s+'`):
  - `submitter.py`: `hashlib`, `importlib.util`, `json`, `uuid`, `dataclasses`, `datetime`, `pathlib`, plus local `lean_map` / `f7`. All stdlib or same-package.
  - `lean_map.py`: `re` only.
  - `f7.py`: `shutil`, `subprocess`, `tempfile`, `pathlib`.
- No `socket`, `urllib`, `requests`, or `http` import in any of the three files (the words do not appear in the files at all, docstrings included). `subprocess` appears only in `f7.py` (import at line 36, `subprocess.run` at line 106, `TimeoutExpired` at lines 148/164) — the Lean runner only.
- Cosmetic only: `submitter.py:37` imports `field` from `dataclasses` and never uses it. No behavior attached.

## Check 2 — Two-key gate: PASS

Suite stdout from the verifier's re-run:

```
PASS bundle D-SUBSTANCE-ONLY       BLOCK  reasons ['formal_fail'] pr 0
PASS bundle G-PASS                 SUBMIT reasons [] pr 1
```

- Formal pass alone blocks: `D-NULL` (formal pass, `substance_review: null`) BLOCKs with `['reviewer_null']`, pr 0. Note on naming — see Gap V-2: there is no bundle literally named `D-FORMAL-ONLY`; the formal-only coverage is `D-NULL`, which is the same shape (formal pass, substance null).
- Substance Approved alone blocks: `D-SUBSTANCE-ONLY` (formal `result: fail`, substance Approved) BLOCKs with `['formal_fail']`, pr 0.
- Both keys together pass: `G-PASS` SUBMITs, pr 1.

## Check 3 — Detector wired in: PASS

- The verifier loaded the repo detector directly (`skills/handover/detector/detector.py`) and confirmed `DETECTOR_VERSION = "0.1.0"`. `diff` of the repo detector against the Job 2 folder copy: identical. `diff` of the two `test-cases.json` copies: identical.
- Every receipt in which the detector ran carries `detector_version: "0.1.0"` (R-142, R-500, G-PASS, and the surviving D-UNCLEAR receipt — verified by reading each receipt file). The one receipt with `detector_version: ""` is M-INCOMPLETE, where the detector never ran (`detector: {"verdict": "not_run"}`) because mapping failed first; that is consistent with "0.1.0 whenever the detector ran".
- R-500 blocks on the detector alone (see check 5): active lease, formal pass, substance Approved by a different reviewer — the only blocking reasons are the two tautology signals.

## Check 4 — Erdos 142 replay blocked: PASS

Suite stdout: `PASS bundle R-142 BLOCK reasons ['lease_missing', 'reviewer_null', 'tautology:S-ENUM-1', 'tautology:S-ENUM-2', 'tautology:S-NOADD-1'] pr 0`.

Receipt `receipts/Erdos142.erdos_142_BLOCK_2026-11-28T193300p0000.json`, read by the verifier:

- `decision: "BLOCK"`, `pr_call: null`, `lease_id: ""`.
- `detector: {"verdict": "reject", "signals": ["S-ENUM-1", "S-ENUM-2", "S-NOADD-1"]}` — S-ENUM-2 is named, as the predicate requires.
- `reasons: ["lease_missing", "tautology:S-ENUM-1", "tautology:S-ENUM-2", "tautology:S-NOADD-1", "reviewer_null"]` — exactly the claimed set (order differs from the bundle's `expected_reasons` list; the suite compares as sets).
- `substance: {"verdict": null, "reviewer_id": null}`, `f7_dynamic: {"status": "not_run", "reason": "lean_not_found"}`.
- Zero PR calls: `pr_call` is null in the receipt and the suite printed `pr 0`.

## Check 5 — Erdos 500 replay blocked: PASS

Suite stdout: `PASS bundle R-500 BLOCK reasons ['tautology:S-ENUM-1', 'tautology:S-ENUM-3'] pr 0`.

Receipt `receipts/Erdos500.erdos_500_BLOCK_2026-11-28T193300p0000.json`, read by the verifier:

- `decision: "BLOCK"`, `pr_call: null`, `lease_id: "123e4567-e89b-12d3-a456-426614174000"` (active lease — the detector is the load-bearing block).
- `detector: {"verdict": "reject", "signals": ["S-ENUM-1", "S-ENUM-3"]}`.
- `reasons: ["tautology:S-ENUM-1", "tautology:S-ENUM-3"]` — exactly the claimed set, nothing else.
- `substance: {"verdict": "Approved", "reviewer_id": "reviewer-neon-1"}` — lease + formal + substance all passed; the detector alone blocked it.
- Zero PR calls: `pr_call` null, suite `pr 0`.

## Check 6 — Genuine candidate passes: PASS

Suite stdout: `PASS bundle G-PASS SUBMIT reasons [] pr 1`.

Receipt `receipts/Erdos500.turan-density_SUBMIT_2026-11-28T193300p0000.json`, read by the verifier:

- `decision: "SUBMIT"`, `reasons: []`, `detector: {"verdict": "accept", "signals": []}`, `detector_version: "0.1.0"`.
- All 17 required fields present (checked field by field; `MISSING: []`): `receipt_version`, `submitter_version`, `detector_version`, `problem_id`, `problem_class`, `lease_id`, `formal_check`, `detector`, `substance`, `f7_dynamic`, `mapping`, `decision`, `reasons`, `pr_call`, `bundle_digest`, `timestamp`, `completion_state`.
- Exactly one recorded PR call: `pr_call: {"recorded": true, "problem_id": "Erdos500.turan-density", "repo": "lefttosolve2/open-math-agents", "base": "main", "pr_number": "RECORDED-1"}` and `completion_state: "submitted"`.

## Check 7 — Degraded, null, unclear, rejected, solver-as-reviewer, substance-only all block: PASS

Suite stdout from the verifier's re-run (all six):

```
PASS bundle D-NOLEASE              BLOCK  reasons ['lease_missing'] pr 0
PASS bundle D-NULL                 BLOCK  reasons ['reviewer_null'] pr 0
PASS bundle D-REJECTED             BLOCK  reasons ['substance_rejected'] pr 0
PASS bundle D-SOLVER-REVIEWER      BLOCK  reasons ['reviewer_is_solver'] pr 0
PASS bundle D-SUBSTANCE-ONLY       BLOCK  reasons ['formal_fail'] pr 0
PASS bundle D-UNCLEAR              BLOCK  reasons ['needs_human'] pr 0
```

All six BLOCK with zero PR calls. One caveat on the evidence trail: only the D-UNCLEAR receipt survives on disk (see Gap V-1 — receipt filename collision). The D-NOLEASE, D-NULL, D-REJECTED, D-SOLVER-REVIEWER, and D-SUBSTANCE-ONLY decisions are evidenced by the suite's in-run output above plus the suite's per-bundle receipt check (which reads each receipt file immediately after `submit()` returns, before the next bundle overwrites it), not by surviving receipt files. The gate behavior itself is confirmed; the durability of those five receipts is not.

## Check 8 — Lean term mapping fidelity: PASS

The verifier ran `map_source` and the detector independently (not through `run_tests.py`), using the repo detector and the Job 2 `test-cases.json` as the source of truth:

| Source | Mapped scan | Supplied (Job 2) scan | Match |
|---|---|---|---|
| `lean/erdos142.lean` (`f_k`) | reject `['S-ENUM-1', 'S-ENUM-2', 'S-NOADD-1']` | K-142 reject, same three signals | Yes, exact |
| `lean/erdos500.lean` (`K4Count.value`) | reject `['S-ENUM-1', 'S-ENUM-3']` | K-500 reject, same two signals | Yes, exact |
| `lean/genuine.lean` (`answer500`) | accept `[]` | G-CLOSED accept, no signals | Yes, exact |

Parsed answer shapes checked by the verifier:

- 142: `div(log(sum A in filter(powerset(univ Fin N), APFree), exp((N+1)^2 * |A|)), (N+1)^2)` — the LogSumExp over AP-free subsets, matching K-142's def shape. `proof_uses_answer: true`, `sorry/admit: false`.
- 500: `sum S in powerset(univ Fin n), (-1)^|S| * ite(K4Free S, 1, 0)` — the inclusion-exclusion sum, matching K-500's shape. `proof_uses_answer: true`, `sorry/admit: false`.
- Genuine: `div(5, 9)` — the plain closed form. `proof_uses_answer: true`.
- Observation (not a failure): the mapped 500 term uses `ite` where the Job 2 candidate uses the `indicator` op. The detector produces identical signals either way, so the fidelity bar (same verdict, same signals) is met exactly.

Unmappable case: `M-INCOMPLETE` BLOCKs with `['mapping_incomplete']`, pr 0; its receipt records `mapping: {"status": "incomplete", "answer_def": "mystery", "blocking_unmapped": ["mystery"], "defs_unmapped": [{"name": "mystery", "reason": "unexpected token 'let'"}]}`.

## Check 9 — F7 dynamic runner: PASS

The verifier ran `f7.py` directly against `lean/erdos142.lean`:

- Variant text: `opaque_variant(source, "f_k")` returns error `None`; the variant contains `opaque f_k (k N : ℕ) : ℝ`, contains no `Real.log` (the body is dropped), and keeps `theorem erdos_142`. The body runs from the `:=` line to the next top-level declaration and is removed in full.
- Stub suspicious: `run_f7(..., lean_bin="tests/stub_lean.sh")` returns `{'status': 'suspicious', 'reason': 'proof fails with the target opaque', 'original_exit': 0, 'variant_exit': 1}`.
- Stub genuine: `run_f7(..., lean_bin="tests/stub_lean_always_pass.sh")` returns `{'status': 'genuine', 'reason': 'proof closes with the target opaque', 'original_exit': 0, 'variant_exit': 0}`.
- No Lean: `run_f7(..., lean_bin="/nonexistent/lean")` returns `{'status': 'not_run', 'reason': 'lean_not_found', 'original_exit': None, 'variant_exit': None}`.
- Lean genuinely absent in this environment: `which lean` exits 1, `which lake` exits 1, and `lean_available('lean')` is `False`.
- Missing target: `opaque_variant(source, "no_such_def")` returns `(None, 'target_not_found')`.
- The known gap stands and is honestly recorded (not faked): F7 has never run against real Lean. Owner: Job 5 proof run. No real-Lean run is claimed anywhere in the artifact.

## Check 10 — Types T2, T3, T4: PASS

The verifier ran independent probes (beyond the suite's own type tests):

- `ClearedForPR({"decision": "BLOCK"}, {})` raises `ValueError: ClearedForPR requires a SUBMIT decision, got 'BLOCK'`.
- `ClearedForPR("SUBMIT", {})` (non-dict) raises `ValueError`, got `None`.
- `ClearedForPR({"decision": "SUBMIT"}, {})` constructs without error.
- `RecordingPRClient.create_pr(bundle, {"decision": "SUBMIT"})` (raw dict) raises `TypeError: PR client accepts only ClearedForPR, got dict`.
- `create_pr` with a real `ClearedForPR` records exactly one call (`RECORDED-1`).
- State machine: `verified_locally -> accepted_by_platform` raises (ladder moves one step); `-> submitted` with no evidence raises; `-> submitted` with a BLOCK receipt raises; `-> submitted` with `{"receipt_decision": "SUBMIT", "pr_call": True}` succeeds; `submitted -> accepted_by_platform` with no evidence raises; with `{"platform": "accepted"}` succeeds; `-> merged` with `{"platform": "merged"}` succeeds; `claim("merged")` on a fresh machine raises `ValueError: state merged not observed`.

## Check 11 — Placement decision (harness untouched, tree state): FAIL (narrow, literal)

What passes:

- `git status --porcelain=v1` in `~/workspace/handover-repo` shows exactly one line: `?? skills/handover/harness/` — the pre-existing untracked harness dir, nothing else. No modified or staged file.
- Harness dir untouched: all files dated Nov 28 09:16 (before Job 3), no `decisions.log` (`ls: cannot access ... No such file or directory`), no new files. Full listing matches the pre-existing prototype (`check-harness.py`, `README.md`, `test-manifest.json`, `tests/`).
- No `git checkout`, `reset`, or tree-changing command was run by this verification (read-only `status` / `log` / `rev-parse` / `ls-remote` only).
- `skills/handover/submitter/` does not exist in the repo yet. That is expected, not a failure: placement/commit is run-order step 6, after verifier and judge. The "new home" is planned, not yet realized.

What fails, literally:

- The check's bar says "local main must still be at 6608f08". The verifier measured, with labels:
  - `HEAD = 6608f08d3a272517603d32e463875d0f18958626` (branch `rules/tautology-detector`)
  - `main = 3c581e0e8a104436f810eff224386d24138c238e`
  - `origin/main` (local tracking ref) = `3c581e0e8a104436f810eff224386d24138c238e`
  - live `origin/main` (`git ls-remote origin main`) = `6608f08d3a272517603d32e463875d0f18958626`
  - `git branch -vv` shows `main 3c581e0 [origin/main]` and `rules/tautology-detector 6608f08 [origin/main: ahead 1]`.
- So the local `main` branch ref is at **3c581e0, one behind** the live remote main — exactly as the original parent brief said. The stage1-package "correction" ("local HEAD is 6608f08 and origin/main is 6608f08. They are in sync") is true only for HEAD versus the live remote; it is not true of the local `main` ref, and the local `origin/main` tracking ref is stale at 3c581e0 (no fetch since Job 2's push).
- This is a pre-existing ref state, not a change made by Job 3: nothing in the tree was modified, and Job 3 ran no checkout/reset. But the check as literally written ("local main must still be at 6608f08") does not hold, so I mark it FAIL rather than soften it. The judge should rule on whether the intended bar was HEAD (passes: 6608f08, in sync with live origin/main) or the local `main` ref (fails: 3c581e0). Either way, the recommended fix is a fetch so the local `main` and `origin/main` refs reflect the live remote — owner: next run coordinator.

## Check 12 — Receipts: PASS (with material Gap V-1)

Literal bar, verified by reading all five surviving receipt files field by field (`MISSING: []` on every one):

- All 17 required fields present in every surviving receipt.
- `detector_version: "0.1.0"` on every receipt where the detector ran (R-142, R-500, G-PASS, D-UNCLEAR). M-INCOMPLETE has `""` with detector `not_run` — the detector never ran there, so the "whenever the detector ran" condition holds.
- `f7_dynamic: {"status": "not_run", "reason": "lean_not_found"}` on all three bundles carrying Lean source (R-142, R-500, G-PASS).

Gap V-1 (material, see below) means only 5 of the 10 decisions' receipts survive on disk. The literal field/version conditions hold for every receipt that exists, and the suite validates each receipt in-run before any overwrite, so this check passes on its bar — but the receipt-durability defect is recorded plainly as a gap, not hidden.

## Scope check (task item 11): PASS

- Harness prototype never executed: no `decisions.log` in `skills/handover/harness/`, no new files there, all mtimes Nov 28 09:16 (pre-Job-3).
- No file outside the run folder was modified by this job: repo `git status` shows only the pre-existing untracked harness dir; no `skills/handover/submitter/` was created yet (placement is post-judge); the detector and test-cases copies in the repo and the Job 2 folder are byte-identical.
- This verification's own writes: exactly one file, this report. The suite re-run (instructed) regenerated `receipts/` and rewrote `test-results.json` byte-identically inside the run folder; `__pycache__` was refreshed by imports, also inside the run folder.

---

## Gaps

### Gap V-1 — Receipt filename collision: 5 of 10 receipts overwritten (material)

- Owner: Job 3 coordinator (fix before the submitter ships; the fix is in the run folder, then re-committed).
- Next step: make receipt filenames unique per decision (e.g. include the bundle name or a counter/UUID), re-run the suite, and confirm 10 receipt files survive for the 10 bundles.
- Evidence: after the verifier's re-run, `receipts/` holds 5 files for 10 bundles. All six D-* bundles share `problem_id` `Erdos500.turan-density`, decision BLOCK, and a 1-second-granularity timestamp, so each overwrites the previous; the surviving `Erdos500.turan-density_BLOCK_...json` is D-UNCLEAR (`reasons: ["needs_human"]`, substance Unclear). The D-NOLEASE, D-NULL, D-REJECTED, D-SOLVER-REVIEWER, and D-SUBSTANCE-ONLY receipts are lost from disk. This weakens A6 ("a receipt for every decision") as an audit trail: after the run, five blocked decisions cannot be reconstructed from the receipts directory. The suite's in-run stdout and per-bundle receipt check are the only surviving evidence for those five.

### Gap V-2 — Predicate names a bundle that does not exist: `D-FORMAL-ONLY` (minor)

- Owner: Job 3 coordinator.
- Next step: either add a `D-FORMAL-ONLY.json` bundle or correct predicate check 2's bar to name `D-NULL`.
- Evidence: `bundles/` contains no `D-FORMAL-ONLY.json`. The formal-only case is covered by `D-NULL` (formal pass, `substance_review: null`, BLOCKs with `reviewer_null`), so the gate behavior is proven; only the predicate's bundle name is wrong.

### Gap V-3 — README asserts the judge verdict before the judge runs (minor)

- Owner: Job 3 coordinator.
- Next step: reword until the judge verdict lands.
- Evidence: `README.md` says "Judge verdict DONE, all 12 checks in pred-erdos-job3-v01 pass." At verification time the judge (check 12) has not run. The claim is premature, though the 11 verifier-checked items are as reported here.

### Pre-existing known gaps (confirmed, not new)

- Gap A (from the manifest): F7 dynamic has never run against real Lean; Lean is absent here. Owner: Job 5 proof run.
- Gap B (from the manifest): the Erdos Lean sources are reconstructions from PR descriptions, not the actual PR files. Owner: Job 5 proof run.
- Gap C (from the manifest): the PR client is a recording stand-in; no real PR is opened. Owner: Job 4/Job 5.

---

## Verdict summary

| Check | Result |
|---|---|
| 1. Suite re-run 29/29, stdlib-only, no network | PASS |
| 2. Two-key gate | PASS |
| 3. Detector wired in, version 0.1.0 | PASS |
| 4. Erdos 142 replay blocked | PASS |
| 5. Erdos 500 replay blocked (detector alone) | PASS |
| 6. Genuine candidate passes, 1 PR call | PASS |
| 7. Degraded/null/unclear/rejected/solver-as-reviewer/substance-only block | PASS |
| 8. Lean term mapping fidelity | PASS |
| 9. F7 dynamic runner (stub + honest not_run) | PASS |
| 10. Types T2, T3, T4 | PASS |
| 11. Placement / harness untouched / tree state | **FAIL (narrow, literal: local `main` ref is 3c581e0, not 6608f08; harness untouched and HEAD at 6608f08 hold)** |
| Receipts (task item 10 in the brief; predicate check 3/6 evidence) | PASS, with material Gap V-1 |

**Total: 10 of 11 verifier checks PASS, 1 FAIL.** Check 12 (judge) is not this verifier's to call. The single FAIL is a pre-existing git-ref state (local `main` at 3c581e0, one behind live origin/main at 6608f08), not a defect in the choke point code or a change made by Job 3; the judge should rule on whether the intended bar was HEAD (which passes) or the local `main` ref (which fails). Separately, Gap V-1 (receipt filename collision losing 5 of 10 receipts) should be fixed before the submitter ships, even though it does not change any gate outcome.

---

## Re-verification, fix cycle 2

- Re-verifier: independent subagent, fresh context, fix cycle 2. No code, bundle, or test file was modified. The only file written by this re-verification is this appended section. Cost $0: no paid calls. Date: Nov 28, 2026.
- Method: read the first verifier's report above, `stage2-manifest.md`, `decision-trail.log`, and `test-results.json`; re-ran the suite myself; read all 10 receipts field by field with an independent script; read `submitter.py` receipt-naming code; ran read-only git commands only (`status`, `branch`, `rev-parse`, `log`, `ls-remote`) in `~/workspace/handover-repo`.

1. **Suite re-run: PASS.** `cd ~/workspace/handover-erdos-job3-chokepoint-2026-11-28 && python3 run_tests.py` — exit code 0, output ends `total: 30/30 tests pass` (was 29/29; the new `receipts-one-per-bundle` test accounts for the +1). `test-results.json` sha256 before and after the re-run: `aff2fe2a7c788deb1b9fcfa7d381d2992072cb7b1d04d6b13dd107a0b2d252ac` — byte-identical. Claimed 30/30 reproduced.
2. **V-1 fix (receipt filename collision): PASS.** `receipts/` holds 10 files for the 10 bundles, 10 distinct. Every filename carries a microsecond timestamp (`...T194158u555484p0000_...`) and an 8-hex bundle-digest suffix, and the re-verifier's script confirmed each filename suffix equals that receipt's `bundle_digest[:8]` for all 10. `submitter.py:341` builds the timestamp with `timespec="microseconds"`; `submitter.py:564-566` builds the filename as `safe_id_decision_stamp_digest[:8]`. All 10 receipts have `MISSING: []` across all 17 required fields; 10 distinct `bundle_digest` values. The six D-* decisions each survive with their own receipt (lease_missing, reviewer_null, substance_rejected, reviewer_is_solver, formal_fail, needs_human).
3. **V-2 fix (wrong bundle name): PASS.** `stage2-manifest.md` check 2 PASS bar now reads: "D-NULL (formal pass, substance null) and D-SUBSTANCE-ONLY both BLOCK, G-PASS SUBMITs." `bundles/D-NULL.json` exists: formal `result: pass`, axioms in allowlist, `sorry`/`admit` false, `substance_review: null`, active lease — the formal-only shape. It BLOCKs with `['reviewer_null']`, pr 0 (suite stdout and its surviving receipt). Observation, not a failure: `stage2-manifest.md:52` (run-order step 2 bundle list) still enumerates the non-existent `D-FORMAL-ONLY` among the bundles; only the normative check-2 bar was corrected. Cosmetic leftover for the coordinator to clean.
4. **V-3 fix (premature judge claim): PASS.** `README.md:5` now reads "Predicate pred-erdos-job3-v01, 12 checks. Judge verdict: pending." No "DONE" verdict claim remains anywhere in README.md (grep for `judge|DONE` returns only the pending line and a file-list mention of `judge-verdict.md`). Observation, not a failure: `README.md:49` still says "Runs the full suite: 29 tests" while the suite now has 30 tests. Cosmetic staleness from the added receipts test.
5. **Check 11 corrected premise: PASS.** Read-only git checks in `~/workspace/handover-repo` confirm the manifest's stated pre-existing state exactly: current branch `rules/tautology-detector` at `6608f08d3a272517603d32e463875d0f18958626`; `main` ref at `3c581e0e8a104436f810eff224386d24138c238e`; `origin/main` tracking ref stale at `3c581e0e8a104436f810eff224386d24138c238e`; live `origin/main` via `git ls-remote origin main` at `6608f08d3a272517603d32e463875d0f18958626`; `git status --porcelain=v1` shows exactly one line, `?? skills/handover/harness/` — the pre-existing untracked harness dir, no modified or staged files, no new files in the repo. Job 3 changed nothing in the tree. No checkout, reset, or tree-changing command was run by this re-verification.
6. **Load-bearing results unchanged: PASS.** R-142 receipt: BLOCK, reasons `['lease_missing', 'tautology:S-ENUM-1', 'tautology:S-ENUM-2', 'tautology:S-NOADD-1', 'reviewer_null']`, detector reject with S-ENUM-1/2 and S-NOADD-1, `pr_call: null`, `detector_version: "0.1.0"`. R-500 receipt: BLOCK, reasons exactly `['tautology:S-ENUM-1', 'tautology:S-ENUM-3']`, detector reject with those two signals, active lease, substance Approved by a different reviewer, `pr_call: null`. G-PASS receipt: SUBMIT, reasons `[]`, exactly one recorded PR call (`pr_number: "RECORDED-1"`, repo `lefttosolve2/open-math-agents`, base `main`), `completion_state: "submitted"`. Mapping fidelity: suite output `map erdos142.lean reject ['S-ENUM-1', 'S-ENUM-2', 'S-NOADD-1']`, `map erdos500.lean reject ['S-ENUM-1', 'S-ENUM-3']`, `map genuine.lean accept []`, `map unmappable.lean mapped=False`. F7 stub tests: `f7 stub suspicious: suspicious`, `f7 stub genuine: genuine`, `f7 no lean: not_run`, `f7 target missing` — all pass; all three Lean-carrying receipts record `f7_dynamic: {"status": "not_run", "reason": "lean_not_found"}`.
7. **Scope limits still hold: PASS.** Harness prototype never executed: no `decisions.log` in `skills/handover/harness/` (`ls: cannot access ... No such file or directory`), all harness files still dated Nov 28 09:16, and `find ... -newer stage2-manifest.md` returns nothing under the harness dir. No file outside the run folder was modified by this job: repo `git status` shows only the pre-existing untracked harness dir; `skills/handover/submitter/` does not exist in the repo yet (placement is post-judge, as before). This re-verification's own writes: exactly one appended section in this report; the suite re-run regenerated `receipts/` and rewrote `test-results.json` byte-identically inside the run folder.

## Re-verification verdict summary

| Predicate check | Result |
|---|---|
| 1. Suite re-run 30/30, stdlib-only, no network | PASS |
| 2. Two-key gate (D-NULL) | PASS |
| 3. Detector wired in, version 0.1.0 | PASS |
| 4. Erdos 142 replay blocked | PASS |
| 5. Erdos 500 replay blocked (detector alone) | PASS |
| 6. Genuine candidate passes, 1 PR call | PASS |
| 7. Degraded/null/unclear/rejected/solver-as-reviewer/substance-only block | PASS |
| 8. Lean term mapping fidelity | PASS |
| 9. F7 dynamic runner (stub + honest not_run) | PASS |
| 10. Types T2, T3, T4 | PASS |
| 11. Placement / harness untouched / tree state (corrected premise) | **PASS** |
| 12. Judge verdict | Not this verifier's to call |

**Updated total: 11 of 11 verifier checks PASS.** Check 12 (judge) is pending and not counted here. All four fix-cycle-2 items are verified fixed: V-1 (10 distinct receipts survive), V-2 (check 2 names D-NULL, which exists and blocks as the formal-only case), V-3 (README says judge verdict pending), and check 11 (premise now matches the measured pre-existing repo state exactly). Two cosmetic leftovers noted above, neither affecting any check: `stage2-manifest.md:52` still lists `D-FORMAL-ONLY` in the run-order bundle enumeration, and `README.md:49` still says "29 tests" where the suite now has 30.
