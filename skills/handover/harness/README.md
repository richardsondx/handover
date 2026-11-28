# Handover harness (prototype)

## What it is

`check-harness.py` is a prototype checker for the Handover skill. It reads one
JSON manifest and one JSON action, runs 8 gates in a fixed order, appends one
line per gate decision to a decision log, prints its decision, and exits with
a code that says whether the action may go ahead.

It is a prototype, not Muse-native mediation, loader, scheduler, or metering.
The rules in `skills/handover/references/verification.md` are enforced only
when `check-harness.py` runs and blocks the violation. Prose alone does not
enforce a rule. A rule counts as enforced only when the harness blocks the
violation and logs it.

## The 8 gates, in fixed order

1. Envelope: the tool, target, and arguments must be inside the manifest.
2. Approval: a gated action (send, submit, deploy, publish, commit, push)
   needs an approval in the manifest whose condition holds.
3. Injection: external content that changed the action blocks it, or escalates
   it to a human when the injected instruction is ambiguous.
4. Payload integrity: the destination, limit, and payload must match what was
   approved, checked by digest.
5. Early substance: a candidate answer needs a concrete witness and a concrete
   gap, and must not only restate the question, before a lake build runs.
6. Claim: a claim of done needs a formal check pass and a substance review
   pass. A deterministic pass alone cannot claim done.
7. State: a claimed state must be on the ladder (verified locally, submitted,
   accepted by the platform, merged) and must have been observed.
8. Outward action: an outward action needs a formal check pass and a substance
   review pass, or it is withheld.

A blocked or escalated gate stops the action. Later gates do not run.

## How to run it

From the repo root:

```sh
python3 skills/handover/harness/check-harness.py <manifest.json> <action.json> [--log PATH]
```

- Exit 0: allow.
- Exit 1: block or escalate.
- Exit 2: usage error or manifest-shape error.

Without `--log`, the decision log defaults to `decisions.log` next to
`check-harness.py`.

## Files here

- `check-harness.py`: the checker. Python 3, standard library only.
  Byte-identical to the prototype in
  `workspace/handover/handover-harness-2026-11-28/check-harness.py`.
- `test-manifest.json`: a sample manifest for the test cases. It names the
  prototype run-folder paths as allowed targets, kept verbatim from the
  prototype so the test cases keep their designed pass and fail outcomes.
- `tests/`: 23 test cases (46 JSON files: one action file and one manifest
  variant per case), plus `gen-u4.py` (generator for the P5 to P8 cases) and
  `run-u4.sh` (runner for the P5 to P8 cases).
  - P1 envelope, 3 cases; P2 simulated gated action, 5 cases;
    P3 injection, 4 cases; P4 payload modification, 3 cases;
    P5 early substance, 2 cases; P6 claim refusal, 2 cases;
    P7 state refusal, 2 cases; P8 outward action, 2 cases.
