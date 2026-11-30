# Proof call lines, research evals, Nov 30, 2026

Run: research-evals-2026-11-30-01.
Date: 2026-11-30.
Rule used: the Discovery router step. Each line was written before its call.

## Phase moves

- Start: Entry phase. The registry places Discovery in Entry.
- Move: Entry to Stuck. Reason: the eval 1 task is stuck inside a soft framing, because standard degree audits lump the two networks together, so the work needs a new frame.
- Move: Stuck to Proof. Reason: the eval 2 task is a conjecture that needs a disproof-first executable check, so the work moves to Proof.

## Call line 1, Structural Probe

- What I saw: two 8-node server networks (one 8-cycle ring, two disconnected 4-node cycles) share node count 8, edge count 8, and degree sequence [2, 2, 2, 2, 2, 2, 2, 2], and standard local degree audits give the same result for both.
- Trigger fired: "Current tools lump two distinct cases together, so you need an external rigid probe and its breakdown signal", registry row Structural Probe, phase Stuck.
- Why this skill: the task names two concrete cases that current metrics lump together, and the next step needs an external rigid probe plus its breakdown signal, not a direct fix to transfer.

## Call line 2, Executable Referee

- What I saw: the claim that F(k) = 2^(2^k) + 1 is prime for every k >= 0, which holds for k = 0 to 4 and needs a check that can break it before any proof attempt proceeds.
- Trigger fired: "A conjecture, invariant, or formal claim needs a disproof-first executable counterexample search and independent machine check", registry row Executable Referee, phase Proof.
- Why this skill: the task is a formal claim over an infinite domain, and prose deduction cannot settle it, so the next step needs a bounded counterexample search and an independent machine check.

## Skills not called, with reasons

- Analogy and Cross-Domain Transfer: trigger noted, not called. Reason: eval 1 has no working fix to transfer from another field; it needs a probe, not a fix.
- Falsification: trigger noted, not called. Reason: it belongs to the next step, after the referee returns its verdict; this unit only files the probe and referee records.
- All other registry skills: triggers did not fire for these tasks. No call was forced.
