# Executable Referee handoff, research eval 2, Nov 30, 2026

Run: research-evals, eval 2, executable-referee blind task (Fermat prime trap).
Skill: Executable Referee, as written in skills/executable-referee/SKILL.md.
Guard: full use. Reason: the claim governs whether a proof attempt proceeds, so a missed counterexample costs hours.

## Handoff record (Step 5, all seven fields)

- Claim and scope: For every integer k >= 0, F(k) = 2^(2^k) + 1 is prime. Domain: all non-negative integers k. Disproof condition: any k >= 0 where F(k) has a non-trivial divisor.
- Search bound and method: Local Python script scripts/eval2_counterexample.py. Exhaustive primality check for k = 0 to 5 with deterministic trial division, plus boundary check k = 0 and k = 5. Adversarial cases included: k = 0 (smallest input) and k = 5 (first untested case past the four known primes).
- Counterexample witness: k = 5, F(5) = 4294967297 = 641 * 6700417.
- Referee tier and artifact: Tier 2 exact arithmetic check via local Python script scripts/eval2_counterexample.py, exit 0 on witness verification. F(0) to F(4) confirmed prime (3, 5, 17, 257, 65537) by the same script.
- Verdict: disproven.
- Verification gap: None for the disproof of the universal claim; the scoped claim "prime for k = 0 to 4" is a separate claim and is not substituted silently.
- Next action: Close the universal claim as disproven; hand off the witness. If the scoped range k = 0 to 4 is useful, propose it as a new claim in a separate pass.
