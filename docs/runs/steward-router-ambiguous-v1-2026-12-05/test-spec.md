# Steward Stage 3: Test Spec - SEALED BEFORE ANY PROPOSER CALL

- Date: 2026-12-05
- Material: material.md in this folder, sealed verbatim (538 characters of routed rules).
- Signal: the Stage 2 Charter signal, unchanged. A task is ambiguous when at least 2 of these hold: Signal 1 near balance (larger coupling at most 1.5 times the smaller), Signal 2 the regime default does not solve, Signal 3 exactly 1 of the 8 menu methods solves. Clear tasks here hold 0 signals, ratio at least 2.0, default solves, at least 3 methods solve.
- Family and grading: Heureka estimation family, exact checker ~/workspace/heureka/engine/ym_checker.py with execute_method from ym_full_runner.py. Solved: E0 within 5 percent, gap within 15 percent.
- Arms: (A) silent baseline brief. (C2) router with the new material: on ambiguous tasks the brief is Arm A plus the sealed material block; on clear tasks the brief is Arm A word for word (verified by file diff before any call). No Arm B2: C2 clear briefs are identical to A, so a clear tax of the material cannot occur inside C2; the material-always tax was already measured on Dec 4 (rules arm, 0 losses in 46).
- Calls: one independent call per task per arm, no batching, local Muse subagents only, no OpenRouter, external spend $0. A call that reports tool use beyond opening its own brief file is contaminated: void, log, re-run at most once.
- Pass bars, test set (set1), fixed: C2 beats A in the ambiguous stratum; C2 clear discordant losses vs A at most 1; C2 beats A overall by +3 or more.
- Pass bars, confirmation set (set2), run only if set1 passes, same sealed material and signal: C2 beats A in the ambiguous stratum; C2 clear discordant losses at most 1; C2 beats A overall by +2 or more.
- If set1 fails: one more distinct material variant is allowed on another fresh set, only if the failure analysis names a concrete mechanism. Two failed variants ends the run. No bar moves, ever.
- Judge: a fresh judge, not a proposer and not the coordinator, recomputes all counts from the raw log before any verdict.

## Set 1 (test): seeds scanned upward from 22000, first matches in seed order

| seed | J | K | ratio | stratum | signals | router |
|---|---|---|---|---|---|---|
| 22002 | 0.667 | 0.7046 | 1.0564 | ambiguous | 3 | FIRES |
| 22007 | 0.6796 | 0.7203 | 1.0599 | ambiguous | 3 | FIRES |
| 22023 | 0.9313 | 0.9944 | 1.0678 | ambiguous | 3 | FIRES |
| 22037 | 1.2623 | 1.3294 | 1.0532 | ambiguous | 3 | FIRES |
| 22051 | 1.3421 | 1.3236 | 1.014 | ambiguous | 3 | FIRES |
| 22054 | 0.7398 | 0.7178 | 1.0306 | ambiguous | 3 | FIRES |
| 22057 | 1.1941 | 1.1378 | 1.0495 | ambiguous | 3 | FIRES |
| 22064 | 1.1639 | 1.1509 | 1.0113 | ambiguous | 3 | FIRES |
| 22070 | 1.134 | 1.0617 | 1.0681 | ambiguous | 3 | FIRES |
| 22076 | 1.3787 | 1.3477 | 1.023 | ambiguous | 3 | FIRES |
| 22006 | 0.9292 | 0.3323 | 2.7963 | clear | 0 | silent |
| 22009 | 1.0042 | 0.3132 | 3.2063 | clear | 0 | silent |
| 22010 | 1.2475 | 0.5722 | 2.1802 | clear | 0 | silent |
| 22011 | 0.8163 | 0.3042 | 2.6834 | clear | 0 | silent |
| 22012 | 0.7572 | 0.2693 | 2.8117 | clear | 0 | silent |
| 22014 | 1.3532 | 0.4834 | 2.7993 | clear | 0 | silent |
| 22017 | 0.9245 | 0.3294 | 2.8066 | clear | 0 | silent |
| 22019 | 0.738 | 0.2508 | 2.9426 | clear | 0 | silent |
| 22020 | 1.0284 | 0.4752 | 2.1641 | clear | 0 | silent |
| 22021 | 0.9897 | 0.3843 | 2.5753 | clear | 0 | silent |

## Set 2 (confirmation): seeds scanned upward from 23000, first matches in seed order

| seed | J | K | ratio | stratum | signals | router |
|---|---|---|---|---|---|---|
| 23014 | 1.3359 | 1.3566 | 1.0155 | ambiguous | 3 | FIRES |
| 23018 | 1.3856 | 1.4794 | 1.0677 | ambiguous | 3 | FIRES |
| 23020 | 0.6472 | 0.6675 | 1.0314 | ambiguous | 3 | FIRES |
| 23027 | 1.0627 | 0.9449 | 1.1247 | ambiguous | 3 | FIRES |
| 23029 | 0.8885 | 0.8231 | 1.0795 | ambiguous | 3 | FIRES |
| 23035 | 1.0972 | 1.1225 | 1.0231 | ambiguous | 3 | FIRES |
| 23050 | 1.1294 | 1.1434 | 1.0124 | ambiguous | 3 | FIRES |
| 23139 | 0.875 | 0.8376 | 1.0447 | ambiguous | 3 | FIRES |
| 23144 | 1.3549 | 1.3238 | 1.0235 | ambiguous | 3 | FIRES |
| 23145 | 1.0648 | 1.0599 | 1.0046 | ambiguous | 3 | FIRES |
| 23000 | 1.1022 | 0.5351 | 2.0598 | clear | 0 | silent |
| 23003 | 1.263 | 0.5079 | 2.4867 | clear | 0 | silent |
| 23007 | 0.7662 | 0.3025 | 2.5329 | clear | 0 | silent |
| 23016 | 1.172 | 0.4979 | 2.3539 | clear | 0 | silent |
| 23017 | 1.0097 | 0.4343 | 2.3249 | clear | 0 | silent |
| 23022 | 1.1414 | 0.3873 | 2.9471 | clear | 0 | silent |
| 23025 | 0.8939 | 0.4006 | 2.2314 | clear | 0 | silent |
| 23032 | 1.2475 | 0.4541 | 2.7472 | clear | 0 | silent |
| 23040 | 1.0351 | 0.4852 | 2.1333 | clear | 0 | silent |
| 23041 | 1.0423 | 0.357 | 2.9196 | clear | 0 | silent |
