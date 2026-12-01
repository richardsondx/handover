# Lean adapter

The Lean adapter binds a Research-mode graph to Lean artifacts. It covers theorem-proof tasks. It does not change the graph. It adds the fields a Lean unit records.

## When to use it

Use it when a unit formalizes a definition, proves a theorem, or builds a bridge between existing results in Lean.

## Lean unit fields

Each Lean unit records these fields.

- Exact claim: theorem name and statement, with a link to the source problem or target clause.
- Dependencies: which earlier theorems it uses, and whether each dependency is formally proved, conditional, or unverified (taken as an assumption).
- Proof artifact: file path, project commit, Lean and Mathlib versions, and the command to check it.
- Verification: compiler result plus axiom and sorry audit.
- Status: one of the 9 canonical Research-mode statuses. No other status may appear in a Lean unit.

## Status rules

Lean wording maps onto the canonical 9 statuses. No Lean unit records any other status.

| Lean wording | Canonical status | Note |
| --- | --- | --- |
| proved | formally proved | Only when the compiler passes with no sorry and the axiom audit is clean. |
| conditional | conditional | Stays conditional until its conditions are discharged. |
| sorry | not a status | A unit containing sorry records unverified, or the status its evidence supports short of proved, and the sorry flag. It never records a proved-like status. |
| failed, proof attempt with no counterexample | unverified | A failed proof attempt with no counterexample is not a refutation. |
| failed, with an actual counterexample or disproof | refuted within scope | Only an actual counterexample or disproof maps to a refutation. |
| open | not a status | Use unverified, or the status the evidence supports. |
| unverified | unverified | No evidence on record yet. |

- Lean "sorry" is not a status: it is a proof defect that keeps the obligation unverified. A unit containing sorry records status "unverified" (or the status its evidence supports short of proved) and the sorry flag; it never records a proved-like status.
- A failed proof attempt with no counterexample maps to "unverified", not to a refutation; only an actual counterexample or disproof maps to "refuted within scope".
- A successful compile alone must not mean formally proved. A compile proves only the encoded theorem, under the axioms it used.
- A unit with sorry in it records status unverified, never formally proved. A main target that contains sorry does not close while the sorry stands.
- A unit that compiles only under extra assumptions is conditional. It stays conditional until its conditions are discharged.
- A conditional dependency makes its dependents conditional. The graph does not mark a result complete while a dependency stays conditional.

## Statement fidelity

- Lean verifies that a theorem is proved exactly as written. Compilation alone cannot establish that the statement faithfully captures the intended mathematics.
- A separate statement-fidelity review is still needed. It is a mathematical review, by a reviewer who did not write the statement. It records whether the formal statement matches the intended problem, and what it leaves out.
- The review result is evidence on the unit. It is not a comment in the code.
- The review is recorded in `fidelityReview` on the unit. It holds:
  - `statementAuthor`: the identity that wrote the statement.
  - `reviewer`: the identity that reviewed it. The reviewer must differ from the statement author. A review by the statement author is not a review.
  - `statement`: the exact theorem statement reviewed.
  - `definitions`: the transitive custom definitions the statement depends on: every `def`, `structure`, `class`, and `instance` in its transitive cone, each with its name, kind, and source text. An edit to any of them changes what the theorem means, so the hash covers them too.
  - `contentHash`: the sha256 of the canonical JSON of the statement plus the definitions. Canonical JSON means keys sorted, no spaces, UTF-8.
  - `sanityLemmas`: the two mandatory sanity lemmas, each with its name and statement: a non-trivial witness satisfying all hypotheses, and no custom axiom or opaque definitions in the transitive cone.
  - `result`: `pass` or `fail`. Only `pass` supports a formally proved claim.
- A formalization unit is done when the statement typechecks and the fidelity review passes. A proof unit that claims formally proved must also carry a fidelity review for the statement it proves: proving an unreviewed statement can prove a trivialized statement, so the review is required either way.
- The checker enforces the presence and shape of the record for any Lean unit claiming formally proved, recomputes the hash from the listed statement and definitions, checks that the reviewer differs from the statement author, and checks that both sanity lemmas are recorded with their names and statements.
- The checker does not judge the mathematics. It cannot tell whether the statement matches the intended problem, whether the witness is really non-trivial, or whether a definition trivializes the theorem. It checks that a review record exists, that its hash matches its content, that its reviewer is not its author, and that its sanity lemmas are named. The mathematics is the reviewer's judgment, and the record is the evidence that the review happened.

## Formalize versus prove

- Formalizing a statement and proving an already formalized target are different routes with different checks. Do not merge them into one route.
- Left to Solve lists open problems already stated in Lean separately from problems still waiting for a Lean statement. They need different work plans, different units, and different evidence.
- A formalization unit is done when the statement typechecks and the fidelity review passes. A proof unit is done when the compiler passes with no sorry and the axiom audit is clean.

## Worked shape

For a Yang-Mills mass-gap attempt, the graph could hold these units.

- Formalize the Wilson transfer construction. Status: conditional, while its regularity assumption stays open.
- Derive a uniform positive-energy bound. Status: conditional, while it depends on the conditional construction.
- Connect the limit to the selected reconstructed theory. Status: unverified, while the uniform gap estimate stays unverified.
- Prove the coupling divergence lemma. Status: formally proved, as a side result. It does not close the gap obligation.
- The main target does not close while it contains sorry, and while the Wilson-to-uniform-gap estimate stays unverified.

## Checker

- scripts/check-research-mode.py checks Lean units in a graph file. It rejects any Lean unit status outside the canonical 9, a sorry unit recorded as formally proved, and a compile-only proof claim with no axiom audit. It also rejects a unit claiming formally proved with no fidelity review, a review whose hash does not match its statement and definitions, a reviewer who is the statement author, and a review missing a sanity lemma. The checker does not judge the mathematics behind a review.
- The checker runs the project's pinned Lean command only when the manifest lists it. The command, the versions, and the audit output are evidence on the unit.
