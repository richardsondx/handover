"""Read-only comparison of obligation graphs and replay of campaign receipts."""

import argparse
import json
from pathlib import Path
from campaign import audit, digest, read_rows, replay, require, text, norm
import progress_guard


def load(path):
    return json.loads(Path(path).read_text())


def snapshot(graph):
    return {
        text(o, "id"): {
            k: o.get(k)
            for k in (
                "claim",
                "assumptions",
                "dependsOn",
                "proofs",
                "status",
                "evidence",
                "scope",
            )
        }
        for o in graph["obligations"]
    }


def impact(previous, graph):
    now = snapshot(graph)
    dirty = {k for k in set(previous) | set(now) if previous.get(k) != now.get(k)}
    stale = set(dirty)
    alternatives = {}
    for key, o in now.items():
        deps = set(o["dependsOn"])
        require(deps <= now.keys(), "unknown dependency")
        proofs = o.get("proofs")
        if proofs is not None:
            require(
                proofs and len({text(p, "id") for p in proofs}) == len(proofs),
                "invalid proof alternatives",
            )
            for p in proofs:
                require(
                    isinstance(p["uses"], list) and set(p["uses"]) <= deps,
                    "undeclared proof dependency",
                )
                text(p, "evidence")
            require(
                set().union(*(set(p["uses"]) for p in proofs)) == deps,
                "missing proof dependency",
            )
        alternatives[key] = proofs or [dict(id="all", uses=list(deps))]
    # Reject circular support, including a cycle offered as an independent fallback.
    pending = {k: set(o["dependsOn"]) for k, o in now.items()}
    while pending:
        ready = {k for k, deps in pending.items() if not deps}
        require(ready, "cyclic proof dependencies")
        pending = {k: deps - ready for k, deps in pending.items() if k not in ready}
    while True:
        lost = {
            k
            for k, paths in alternatives.items()
            if all(stale.intersection(p["uses"]) for p in paths)
        }
        if lost <= stale:
            break
        stale.update(lost)
    surviving = {
        k: [p["id"] for p in alternatives[k] if not stale.intersection(p["uses"])]
        for k in now.keys() - stale
        if stale.intersection(now[k]["dependsOn"])
    }
    reopen = [
        r["id"]
        for r in graph["routes"]
        if r["status"] in ("abandoned", "stalled")
        and stale.intersection(r["dependencies"])
    ]
    return dict(
        changed=sorted(dirty),
        review=sorted(stale),
        surviving=surviving,
        reopen=sorted(reopen),
    )


def validate(graph, policy, ledger, root):
    require(digest(graph["target"]) == policy["target"], "wrong campaign target")
    require(digest(graph) == policy["graph"], "graph revision not approved")
    rows = list(read_rows(ledger))
    report = replay(rows, policy, root)
    # The approved graph digest binds the journal to the campaign.
    history = graph.get("progressHistory")
    checked = progress_guard.verify(history)
    require(history[0]["initial"] == "open", "campaign starts open")
    require(
        checked["target"] == graph["target"]["statement"]
        and checked["scope"] == policy["target"],
        "progress scope mismatch",
    )
    batches = {}
    for row in rows:
        if "campaign" in row and row["progress"]["kind"] != "control":
            batches.setdefault(row["campaign"]["pass"], []).append(row["campaign"])
    require(len(history) == len(batches) + 1, "one progress decision per pass")
    for entry, batch in zip(history[1:], batches.values()):
        claim = entry["claim"]
        require(
            norm(claim["route"]) == norm(batch[0]["route"])
            and claim["evidence"] == digest([c["evidence"]["sha256"] for c in batch]),
            "progress pass binding",
        )
        if entry["review"]:
            reviewer = entry["review"]["reviewer"]
            require(
                reviewer in policy["reviewers"]
                and reviewer != policy["graph_author"]
                and all(reviewer != c["author"] for c in batch),
                "progress reviewer",
            )
        if claim["kind"] == "target":
            require(
                set(policy["blockers"]) <= set(report["settled"]), "unsettled target"
            )
    require(
        graph["researchPasses"] == report["passes"]
        and graph["passesWithoutObligationChange"] == report["stagnant"],
        "campaign counters disagree",
    )
    now = snapshot(graph)
    require(set(policy["blockers"]) <= now.keys(), "unknown campaign blocker")
    routes = {r["id"]: r for r in graph["routes"]}
    for entry in report["route_passes"]:
        require(
            routes[entry["route"]]["frontierAudit"]["obligationId"] == entry["blocker"],
            "route scope mismatch",
        )
    for k, o in now.items():
        if k in report["settled"] or (
            k in policy["blockers"]
            and o["status"] in ("formally proved", "refuted within scope")
        ):
            require(report["settled"].get(k) == o["status"], "settlement mismatch")
    changes = impact(policy["basis"], graph)
    for k in changes["review"]:
        review = policy.get("rechecks", {}).get(k, {})
        require(
            review.get("graph") == policy["graph"]
            and review.get("reviewer") in policy["reviewers"]
            and review["reviewer"] != policy["graph_author"],
            "stale dependency: " + k,
        )
        text(review, "ruling")
    for route in changes["reopen"]:
        text(policy["route_decisions"], route)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("snapshot", "diff", "audit"))
    parser.add_argument("graph")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()
    g = load(args.graph)
    if args.mode == "snapshot":
        result = snapshot(g)
    elif args.mode == "diff":
        require(len(args.files) == 1, "expected next graph")
        new = load(args.files[0])
        require(new["target"] == g["target"], "target changed: review entire campaign")
        result = impact(snapshot(g), new)
    else:
        require(args.files, "expected at least one ledger")
        result = audit(args.files)
        result["graph_passes"] = g.get("researchPasses", 0)
        result["graph_stall"] = g.get("passesWithoutObligationChange", 0)
        result["check_counter_scope"] = result["graph_stall"] > result["graph_passes"]
    print(json.dumps(result, sort_keys=True))
    return int(bool(result.get("conflicts")))


if __name__ == "__main__":
    raise SystemExit(main())
