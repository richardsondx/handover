"""Shared read-only campaign referee. Only the supervisor supplies the trust file."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import unicodedata


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def text(obj, key):
    value = obj.get(key)
    require(
        isinstance(value, str) and value.strip() and value == value.strip(),
        "invalid " + key,
    )
    return value


def digest(value):
    raw = json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode()
    return sha256(raw).hexdigest()


def read_rows(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            require(isinstance(row, dict), "expected a checkpoint object")
            yield row


def norm(s):
    # Keep operators and negation intact. Never infer a logical equivalence from words.
    return " ".join(unicodedata.normalize("NFC", s).split())


def audit(paths):
    """Reconcile branches by ID and content. Report claims without granting credit."""
    seen, examples, conflicts, repeated = {}, {}, set(), []
    kinds, blockers, changes = Counter(), Counter(), Counter()
    declared = Counter()
    runs, rounds = set(), set()
    refs, unbound, shared = set(), 0, 0
    for path in paths:
        local = set()
        for row in read_rows(path):
            p = row["progress"]
            key = text(p, "id")
            h = digest(row)
            if key in local or (key in seen and seen[key] != h):
                conflicts.add(key)
            local.add(key)
            if key in seen:
                shared += int(seen[key] == h)
                continue
            seen[key] = h
            b = text(p, "blocker_id")
            runs.add(text(p, "run_id"))
            if type(row.get("round_index")) is int:
                rounds.add((p["run_id"], row["round_index"]))
            kinds[text(p, "kind")] += 1
            blockers[b] += 1
            declared.update(p.get("counts", {}))
            changes[(p.get("delta") or {}).get("kind", "initial")] += 1
            ref = row.get("execution_receipt")
            if ref:
                refs.add(digest(ref))
            if not (row.get("campaign") or {}).get("evidence"):
                unbound += 1
            signature = (
                b,
                digest(row.get("required_scope")),
                norm(text(row, "fingerprint")),
            )
            if "campaign" in row:
                c = row["campaign"]
                signature = (
                    b,
                    digest(row["test_scope"]),
                    *(norm(text(c, k)) for k in ("claim", "mechanism", "input")),
                )
            if signature in examples:
                repeated.append([examples[signature], key])
            else:
                examples[signature] = key
    return dict(
        mode="audit-only",
        distinct_runs=len(runs),
        observed_run_rounds=len(rounds),
        unique_ids=len(seen),
        shared_rows=shared,
        conflicts=sorted(conflicts),
        declared=dict(declared) if not conflicts else None,
        kinds=kinds,
        blockers=blockers,
        delta_kinds=changes,
        receipt_refs=len(refs),
        without_artifact_binding=unbound,
        repeat_candidates=repeated,
        credit="not adjudicated",
        decision="resolve_conflicts" if conflicts else "review",
    )


def artifact(root, evidence):
    path = (root / text(evidence, "path")).resolve()
    require(
        path.is_relative_to(root) and path.is_file(), "artifact outside root or missing"
    )
    content = path.read_bytes()
    require(content.strip(), "empty result")
    got = sha256(content).hexdigest()
    require(got == text(evidence, "sha256"), "artifact digest mismatch")
    return got


def classify(c):
    """Classify reviewed implications, never estimate percentage solved."""
    relation = text(c, "relation")
    fields = {
        "discharged": ["implication", "verdict"],
        "strictly_simplified": [
            "old_implies_new",
            "new_implies_parent",
            "strict_witness",
        ],
        "transferred": ["source", "locator", "hypothesis_map", "implication"],
        "equivalent": ["old_implies_new", "new_implies_old"],
        "clarified": ["residual"],
        "displaced": ["residual"],
        "regressed": ["extra_assumption"],
    }
    require(relation in fields, "unknown proof relation")
    for k in fields[relation]:
        text(c, k)
    if relation == "discharged":
        require(
            c["verdict"] in ("formally proved", "refuted within scope"),
            "invalid settlement",
        )
    return relation


def review(row, trust, root):
    p, c = row["progress"], row["campaign"]
    rid = text(p, "id")
    for k in (
        "author",
        "claim",
        "mechanism",
        "input",
        "before",
        "after",
        "discriminator",
        "pass_action",
        "fail_action",
        "next_action",
        "maturity",
        "route",
        "target",
    ):
        text(c, k)
    require(
        norm(c["pass_action"]) != norm(c["fail_action"]), "test cannot change decision"
    )
    require(c["target"] == text(trust, "target"), "target mismatch")
    require(norm(c["before"]) != norm(c["after"]), "unchanged finding")
    for scope in ("required_scope", "test_scope"):
        for k in ("law", "quantifier", "regime", "limit_order"):
            text(row[scope], k)
    text(p, "decision")
    text(p, "run_id")
    require(c["next_action"] == row.get("next_action"), "inconsistent next action")
    proof = artifact(root, c["evidence"])
    require(
        row.get("started") is True and row.get("execution_receipt") == proof,
        "execution receipt must bind artifact",
    )
    approval = trust["reviews"][rid]
    require(approval["row"] == digest(row), "review is for another revision")
    reviewer = text(approval, "reviewer")
    require(
        reviewer != c["author"] and reviewer in trust["reviewers"],
        "independent reviewer required",
    )
    for field in ("challenge", "ruling"):
        text(approval, field)
    require(approval["accepted"] is True, "review pending or rejected")
    kind = p["kind"]
    require(kind in ("control", "research"), "unknown checkpoint type")
    counts = p["counts"]
    require(
        all(type(x) is int for x in counts.values())
        and counts
        == dict(
            research_completed=int(kind == "research"),
            controls_completed=int(kind == "control"),
        ),
        "one completed unit per receipt",
    )
    require(
        c["maturity"]
        in ("control", "empirical", "literature", "conditional", "proof", "refutation"),
        "invalid evidence maturity",
    )
    require(
        (c["maturity"] == "control") == (kind == "control"),
        "control counted as research",
    )
    relation = classify(c)
    if relation in ("discharged", "strictly_simplified", "transferred", "equivalent"):
        require(
            row["required_scope"] == row["test_scope"]
            and c["maturity"] in ("proof", "refutation"),
            "unproved or mismatched bridge",
        )
    if relation in ("strictly_simplified", "transferred", "equivalent"):
        require(c["maturity"] == "proof", "positive bridge needs proof")
    if relation == "discharged":
        require(
            c["maturity"]
            == ("proof" if c["verdict"] == "formally proved" else "refutation"),
            "proof direction mismatch",
        )
    require(
        bool(row.get("close_leaf")) == (relation == "discharged"), "closure mismatch"
    )
    if row.get("close_leaf"):
        require(row["implication"] == c["implication"], "closure implication mismatch")
        require(
            row.get("evidence_type")
            in ("proof", "counterexample", "certified_enclosure"),
            "invalid settlement evidence",
        )
        require(row.get("independent_verification") == reviewer, "reviewer mismatch")
    if row.get("verified_goal"):
        require(
            row["verified_goal"]["target_id"] == trust["target"] == row["goal_id"],
            "assembly targets another goal",
        )
        require(
            row["verified_goal"]["verdict"] in ("proved", "disproved"),
            "invalid parent outcome",
        )
        require(
            relation == "discharged"
            and row["verified_goal"]["independent_verifier"] == reviewer,
            "invalid parent reviewer",
        )
        require(
            approval.get("parent_checked") is True,
            "independent assembly review required",
        )
    return proof, relation


def replay(rows, policy, root):
    """Fold a trusted ordered history. A run ID is not a new campaign."""
    root = Path(root).resolve(strict=True)
    require(
        type(policy["version"]) is int
        and policy["version"] == 1
        and isinstance(policy["reviewers"], list),
        "bad supervisor policy",
    )
    require(rows and digest(rows) == policy["head"], "unanchored or truncated history")
    legacy = policy.get("legacy_count", 0)
    opening = policy.get("opening_review")
    require(type(legacy) is int and 0 <= legacy <= len(rows), "bad legacy boundary")
    require(
        (legacy == len(rows)) == (opening is not None),
        "need a new reviewed record or approved opening",
    )
    if opening is not None:
        require(
            opening["head"] == policy["head"]
            and opening["target"] == policy["target"]
            and opening["reviewer"] in policy["reviewers"]
            and opening["reviewer"] != text(policy, "graph_author")
            and opening["accepted"] is True,
            "invalid opening review",
        )
        for k in ("prior_stalls", "budget_ruling", "new_discriminator"):
            text(opening, k)
    if legacy:
        require(
            digest(rows[:legacy]) == policy["legacy_hash"], "historical prefix changed"
        )
        text(policy, "migration_review")
        require(
            policy["migration_reviewer"] in policy["reviewers"], "unapproved migration"
        )
    seen, receipts, work, settled = set(), set(), {}, {}
    passes, routes, stalls, classes = {}, Counter(), Counter(), Counter()
    frontier, conclusions, receipts_by_claim = {}, {}, {}
    total, controls, stagnant = 0, 0, 0
    batches, sizes, discriminators = Counter(), Counter(), set()
    budget = policy.get("pass_cap", 15)
    require(type(budget) is int and budget > 0, "invalid pass cap")
    last = None
    for i, row in enumerate(rows):
        p = row["progress"]
        key = text(p, "id")
        require(key not in seen, "duplicate checkpoint")
        seen.add(key)
        if i < legacy:
            require("campaign" not in row, "cannot migrate reviewed format as legacy")
            continue
        c = row["campaign"]
        receipt, relation = review(row, policy, root)
        require(
            receipt not in receipts,
            "reused evidence: supply a distinct result artifact",
        )
        receipts.add(receipt)
        blocker = text(p, "blocker_id")
        require(blocker in policy["blockers"], "unknown blocker")
        require(
            policy["blockers"][blocker] == digest(row["required_scope"]),
            "blocker scope drift",
        )
        if p["kind"] == "control":
            controls += 1
            continue
        # IDs are reviewer-approved semantic keys; titles, branch and run do not distinguish work.
        claim = norm(c["claim"])
        aliases = policy.get("aliases", {})
        claim = aliases.get(claim, claim)
        require(claim not in aliases, "aliases must point directly to canonical keys")
        signature = (
            blocker,
            claim,
            norm(c["mechanism"]),
            norm(c["input"]),
            digest(row["test_scope"]),
        )
        require(
            signature not in work,
            "duplicate research: consolidate with " + work.get(signature, ""),
        )
        work[signature] = key
        # Compress repeated claims without discarding the original ledger or minority findings.
        receipts_by_claim.setdefault((blocker, claim), []).append(key)
        if relation in (
            "discharged",
            "strictly_simplified",
            "transferred",
            "equivalent",
        ):
            conclusions.setdefault((blocker, claim), set()).add(
                c.get("verdict", relation)
            )
        frontier[blocker] = dict(
            id=key,
            claim=claim,
            finding=c["after"],
            relation=relation,
            remaining=c.get("residual"),
            next_action=c["next_action"],
            maturity=c["maturity"],
            evidence=receipt,
            route=c["route"],
        )
        require(blocker not in settled, "settled blocker needs dependency review")
        n = c["pass"]
        require(type(n) is int and n > 0, "invalid pass")
        route = norm(c["route"])
        entry = (blocker, route)
        sizes[n] += 1
        require(sizes[n] <= budget, "pass capacity exceeded")
        if n != last:
            require(n == len(passes) + 1, "pass reset or gap")
            require(n <= 6, "six-pass ceiling: stop and report")
            require(routes[entry] < 2, "route exhausted: reframe or stop")
            if not routes[entry]:
                require(len(routes) < 3, "three-route ceiling")
                if any(b == blocker for b, _ in routes):
                    text(c, "reframe")
                    require(
                        norm(c["discriminator"]) not in discriminators,
                        "renamed route: discriminator already used",
                    )
            passes[n] = (entry, norm(c["discriminator"]), p["run_id"])
            routes[entry] += 1
            stalls[blocker] += 1
            stagnant += 1
            last = n
        require(
            passes[n][0] == entry and passes[n][2] == text(p, "run_id"),
            "pass mixes routes or batches",
        )
        discriminators.add(norm(c["discriminator"]))
        batches[p["run_id"]] += 1
        total += 1
        classes[relation] += 1
        if relation == "discharged":
            settled[blocker] = c["verdict"]
            stalls[blocker] = 0
            stagnant = 0
    if opening is not None:
        return dict(
            target=policy["target"],
            head=policy["head"],
            historical_uncredited=legacy,
            passes=0,
            stagnant=0,
            route_passes=[],
            research=0,
            controls=0,
            settled={},
            decision="reviewed_opening",
        )
    require(total > 0, "no current research pass")
    decision = (
        "stop_and_report"
        if last == 6
        else ("reframe_or_stop" if routes[passes[last][0]] >= 2 else "continue")
    )
    return dict(
        target=policy["target"],
        head=policy["head"],
        historical_uncredited=legacy,
        passes=last,
        stagnant=stagnant,
        blocker_stalls=dict(stalls),
        route_passes=[
            dict(blocker=b, route=r, passes=n) for (b, r), n in routes.items()
        ],
        frontier=frontier,
        claim_groups=[
            dict(
                blocker=b,
                claim=k,
                checkpoints=ids,
                reviewed_relations=sorted(conclusions.get((b, k), set())),
            )
            for (b, k), ids in receipts_by_claim.items()
        ],
        batch_research=batches,
        research=total,
        controls=controls,
        relations=classes,
        settled=settled,
        decision=decision,
    )
