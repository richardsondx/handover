# Campaign review

Use this opt-in protocol when successive batches attack the same proof obligation. The supervisor owns the ordered ledger head, blocker identities, aliases, migration boundary, reviewer roster and policy. Obtain them through a separate trusted channel. Anyone who can replace the policy can fabricate a passing history. A digest checks content. It cannot authenticate a reviewer, prove a run occurred or establish a theorem.

## Before the next pass

1. Freeze the target and the exact law, quantifier, regime and order of limits. Name the blocker before splitting branches. Give two formulations of the same lemma the same claim ID. Ask a second reviewer to try to separate them before declaring aliases. Preserve disagreements and negative findings.
2. Audit overlapping branches. Shared IDs with identical rows count once. A conflicting ID or repeated ID in one branch fails reconciliation. Inspect repeat candidates manually. Resolve conflicts before selecting a single ordered history. The audit never certifies declared totals. Run and round labels are observations, not reconstructed passes.
3. Estimate proof distance by identifying the implication. Discharge requires a scoped proof or refutation. Strict simplification requires the old obligation to imply the new one, a witness against the reverse direction and a sufficient implication to the parent. A transfer records the source, locator, hypothesis map and implication. Equivalence needs both directions. Clarification and displacement retain a residual. Regression names the extra assumption. An easier example on a different law earns no bridge.
4. Have an independent reviewer reproduce the result from the artifact, challenge the weakest inference and record a ruling for this exact row. Separate controls and research. Arithmetic on the same fixture remains a control. Tag the maturity as control, empirical, literature, conditional, proof or refutation. Record actual pass and fail actions before running. Keep both original and failed branches.
5. Resume from the compressed frontier and claim groups, checking the original receipts before relying on a conclusion. Keep blocker IDs stable on reformulation. Treat the strict replay decision as a ceiling inside the original budget. A stall calls for a new discriminator or a stop. A stop requires a report and never awards parent credit.

## Contract

Use Python 3.10+. See scripts/test_campaign.py for a complete synthetic row and policy builder. The builder is a test double only. In production the reviewer issues the approval independently. Preserve all existing Forge fields. Add campaign metadata and set execution_receipt to the SHA-256 hex digest of a distinct nonempty result file inside the artifact directory. Changes invalidate approval. Use immutable inputs throughout both checks.

Use campaign.digest on the parsed JSON value for structured hashes. The policy version is 1. Set target to the digest of the full graph target, head to the digest of the ordered parsed row list, blockers to a map from blocker ID to required_scope digest, reviewers to the allowed independent IDs and reviews to a map keyed by progress.id. Each review contains row digest, reviewer, challenge, ruling and accepted true. Parent assembly also requires parent_checked true. Optional aliases map directly to canonical claim IDs. Use stable normalized mechanism and input keys. The checker handles declared aliases and exact keys only. Reviewers must detect disguised changes.

For existing records freeze the prefix using legacy_count and legacy_hash, with migration_review and migration_reviewer. Preserve earlier budgets and stop decisions when authorizing a new campaign. Older rows cannot earn fresh credit. No attempt is made to infer earlier reviewed passes from legacy round numbers. Never move the boundary to evade a stall.

One reviewed research unit per checkpoint. A numbered pass belongs to one run, blocker and route. Start at 1 and append continuously across batches. Default pass_cap is 15 research units. After two passes on a route, reframe with a new discriminator. Three blocker/route pairs and six passes are ceilings per campaign. Only discharge resets the derived unchanged-obligation count. A control cannot settle a claim. Different reviewers may reproduce a result without counting it twice.

The shared campaign.py and test_campaign.py files in Heureka's Forge scripts and Handover's scripts must match byte for byte. Run both tools for a joint campaign. Forge enforces its full progress and finalization rules. Handover enforces graph and provenance rules. Pin both revisions in the consuming project and require both checks externally to prevent a downgrade to legacy checks.

## Handover commands

From the repository root run

    python3 scripts/campaign_graph.py audit graph.json ledger.jsonl branch.jsonl
    python3 scripts/campaign_graph.py snapshot prior.json
    python3 scripts/campaign_graph.py diff prior.json graph.json
    python3 scripts/check-research-mode.py graph.json --campaign-policy policy.json --ledger ledger.jsonl --artifacts results
    python3 -m unittest discover -s scripts

Set researchChecksVersion to 2 on the existing graph. Keep every v1 research check, including Frontier Audit. Supply the existing sealed run-log flags whenever the graph claims executed tests. Version 2 additionally requires the campaign inputs. Pass the full approved graph digest as policy.graph and the previous authorized snapshot as policy.basis. At initialization have the supervisor inspect and freeze the initial basis. Bind the route's frontierAudit.obligationId to the blocker. Match researchPasses and passesWithoutObligationChange to replay. Preserve older counters in history.

A changed claim, scope, assumption, status, evidence, dependency or proof list requires review. Include versioned evidence digests in the graph so source changes become visible. Dependencies default to a conjunction. Optional proofs are alternative derivations with id, uses (a subset of dependsOn) and evidence. Together they must account for all declared dependencies. Independent surviving proofs stop invalidation. Cycles fail. A change to the target starts a new review.

For each affected ID, including removals, supply policy.rechecks keyed by ID with graph digest, reviewer and ruling. Set policy.graph_author and obtain a different authorized reviewer. Reconsider each affected stalled or abandoned route and record the outcome in policy.route_decisions keyed by route ID. Update statuses or withdraw the dependent claims before approving. Supervisor rulings are external facts. The checker cannot judge their mathematics.

At handoff retain the target, head, frontier, claim groups, surviving alternatives, failed discriminators, review decisions and next action. Keep the underlying graph, ledger, policies and artifacts. On a new project, reproduce the smallest pass and fail, inventory changed hypotheses and reopen every dependent assertion before reuse.

### First launch on a historical ledger

A ledger consisting entirely of an authenticated legacy prefix requires an explicit opening_review in the external policy. Bind head and target, record prior_stalls, budget_ruling and new_discriminator, and obtain accepted true from an allowed reviewer different from graph_author. This opening earns zero research credit. Remove opening_review as soon as a reviewed record exists. Do not grant a fresh budget for a renamed task. Authorize launches separately, bind the exact command and reject reuse of a launch approval.
