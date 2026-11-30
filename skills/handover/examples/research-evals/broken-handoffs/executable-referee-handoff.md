# Executable Referee handoff, DELIBERATELY BROKEN, Nov 30, 2026

This file must fail scripts/check-handover.sh.
Fault: one handoff field is missing from the record below.

Run: research-evals, eval 2, executable-referee blind task (Fermat prime trap).
Skill: Executable Referee, as written in skills/executable-referee/SKILL.md.

## Handoff record (Step 5, one field missing)

- Claim and scope: For every integer k >= 0, F(k) = 2^(2^k) + 1 is prime. Domain: all non-negative integers k. Disproof condition: any k >= 0 where F(k) has a non-trivial divisor.
- Search bound and method: Local Python script scripts/eval2_counterexample.py. Exhaustive primality check for k = 0 to 5 with deterministic trial division, plus boundary check k = 0 and k = 5.
- Counterexample witness: k = 5, F(5) = 4294967297 = 641 * 6700417.
- Referee tier and artifact: Tier 2 exact arithmetic check via local Python script scripts/eval2_counterexample.py, exit 0 on witness check.
- Verdict: disproven.
- Next action: Close the universal claim as disproven; hand off the witness.
