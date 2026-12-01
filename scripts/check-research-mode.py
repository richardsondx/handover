#!/usr/bin/env python3
"""Deterministic check for a Handover Research-mode graph file.

Run from the repo root: python3 scripts/check-research-mode.py FILE.json
or: python3 scripts/check-research-mode.py --minimal FILE.json
Exit 0 only when every check passes. Exit 1 otherwise, with one line per
failed check. Stdlib only. This checks the file, not the model's account
of the run. It proves the record is well formed and that no side result,
conditional result, or sorry-tainted Lean unit is recorded as closing a
blocking obligation. It does not prove the mathematics or the science.

--minimal checks a minimal-obligation-ledger graph (see
skills/handover/references/research-mode-minimal.md): the same target,
obligation, closure, resume, and Lean checks, but no routes and no test
contracts. A minimal graph carrying a non-empty routes list, a non-empty
tests list, or a reframeOrStop record fails: those fields do not exist in
the variant. The stall rule is stop, not rotate: 2 or more passes without
an obligation change require a dead-end report, and the pass cap is 3,
not 6.

Checks:
  1 target: statement, version, and source are present and non-empty.
  2 obligations: unique ids, dependsOn names existing obligations, no
    dependency cycle, every obligation carries a status from the fixed
    vocabulary.
  3 closure: targetComplete is true only when every blocking obligation
    is settled, formally proved or refuted within scope, and the
    target.settlement record names the terminal state of each
    obligation with a kind that follows from it. A side result never
    sets it.
  4 routes: at most 3 active, each with rationale, bottleneck, failure
    condition, and a status from active, stalled, abandoned, done.
  5 tests: each contract names at least one existing route, lists at
    least 3 outcomes including inconclusive and execution error, and
    its actions are not all identical.
  6 stall: passesWithoutObligationChange of 2 or more requires a
    reframeOrStop record. Progress that resets that counter is only a
    blocking obligation reaching a new terminal settled state (formally
    proved or refuted within scope) or a new route opening with a
    discriminating test; a cosmetic status change does not reset it.
    The graph holds no obligation history, so the checker cannot prove
    a reset was legitimate: the reset rule is a coordinator rule the
    checker audits through the cap and the reframe record. The cap:
    researchPasses at 6 or more requires a non-empty deadEndReport naming
    what stopped.
    In --minimal mode the stall rule is stop, not rotate: 2 or more
    passes without an obligation change require a deadEndReport, and the
    cap is 3 passes, not 6. Routes, tests, and reframeOrStop are
    forbidden in minimal mode and fail the graph.
  7 resume: a priorRunStatus, when present, carries a status from the
    fixed vocabulary, and an interrupted prior run names its
    interrupted units.
  8 lean: a Lean unit status must come from the canonical 9; a Lean
    unit with sorry true and status formally proved fails; compile-only
    evidence must not yield formally proved without an axiom audit; a
    Lean unit whose status is sorry, proved, failed, or open fails as
    off-enum.
"""

import json
import sys
from pathlib import Path

STATUSES = {
    "formally proved",
    "conditional",
    "bounded probe",
    "literature support",
    "empirical observation",
    "expert judgment",
    "refuted within scope",
    "interrupted",
    "unverified",
}

ROUTE_STATUSES = {"active", "stalled", "abandoned", "done"}

# The two terminal settled states. A blocking obligation in any other
# status is still open and can never close a target.
SETTLED = {"formally proved", "refuted within scope"}


def fail(checks, name, detail):
    checks.append(f"FAIL {name}: {detail}")


def check_target(graph, checks):
    target = graph.get("target")
    if not isinstance(target, dict):
        fail(checks, "target", "target is missing or not an object")
        return
    for field in ("statement", "version", "source"):
        if not isinstance(target.get(field), str) or not target[field].strip():
            fail(checks, "target", f"target.{field} is missing or empty")


def check_obligations(graph, checks):
    obligations = graph.get("obligations")
    if not isinstance(obligations, list):
        fail(checks, "obligations", "obligations is missing or not a list")
        return []
    ids = []
    for ob in obligations:
        if not isinstance(ob, dict):
            fail(checks, "obligations", "an obligation is not an object")
            continue
        oid = ob.get("id")
        if not isinstance(oid, str) or not oid:
            fail(checks, "obligations", "an obligation has no id")
            continue
        if oid in ids:
            fail(checks, "obligations", f"duplicate obligation id {oid}")
        ids.append(oid)
        status = ob.get("status")
        if status not in STATUSES:
            fail(checks, "obligations", f"obligation {oid} has status {status!r}, not in the fixed vocabulary")
        evidence = ob.get("evidence")
        if evidence is not None:
            if not isinstance(evidence, dict):
                fail(checks, "obligations", f"obligation {oid} evidence is not an object")
            elif evidence.get("status") not in STATUSES:
                fail(checks, "obligations", f"obligation {oid} evidence status {evidence.get('status')!r} is not in the fixed vocabulary")
            elif evidence.get("status") != status:
                fail(checks, "obligations", f"obligation {oid} status {status!r} does not match its evidence status {evidence.get('status')!r}")
    for ob in obligations:
        if not isinstance(ob, dict):
            continue
        for dep in ob.get("dependsOn", []):
            if dep not in ids:
                fail(checks, "obligations", f"obligation {ob.get('id')} depends on unknown obligation {dep}")
    # Cycle check over dependsOn edges.
    edges = {ob["id"]: [d for d in ob.get("dependsOn", []) if d in ids]
             for ob in obligations if isinstance(ob, dict) and isinstance(ob.get("id"), str)}
    visiting, done = set(), set()

    def visit(node, path):
        if node in done:
            return
        if node in visiting:
            fail(checks, "obligations", "dependency cycle: " + " -> ".join(path + [node]))
            return
        visiting.add(node)
        for nxt in edges.get(node, []):
            visit(nxt, path + [node])
        visiting.discard(node)
        done.add(node)

    for node in edges:
        visit(node, [])
    return [ob for ob in obligations if isinstance(ob, dict) and isinstance(ob.get("id"), str)]


def check_closure(graph, obligations, checks):
    for ob in obligations:
        if not isinstance(ob, dict):
            continue
        evidence = ob.get("evidence") or {}
        if evidence.get("sideResultId"):
            fail(checks, "closure",
                 f"obligation {ob.get('id')} cites side result {evidence.get('sideResultId')} as its evidence")
    if graph.get("targetComplete") is not True:
        return
    ids = [ob.get("id") for ob in obligations if isinstance(ob, dict)]
    if not ids:
        fail(checks, "closure", "targetComplete is true but no blocking obligations exist to settle")
        return
    for ob in obligations:
        if not isinstance(ob, dict):
            continue
        if ob.get("status") not in SETTLED:
            fail(checks, "closure",
                 f"targetComplete is true but obligation {ob.get('id')} is {ob.get('status')!r}, not settled")
    target = graph.get("target") or {}
    settlement = target.get("settlement")
    if not isinstance(settlement, dict):
        fail(checks, "closure", "targetComplete is true but target.settlement is missing")
        return
    settled_map = settlement.get("obligations")
    if not isinstance(settled_map, dict):
        fail(checks, "closure", "targetComplete is true but target.settlement.obligations is missing")
        return
    for oid in ids:
        if oid not in settled_map:
            fail(checks, "closure", f"target.settlement names no terminal state for obligation {oid}")
        elif settled_map[oid] not in SETTLED:
            fail(checks, "closure",
                 f"target.settlement records obligation {oid} as {settled_map[oid]!r}, not a settled state")
        else:
            status = next(ob.get("status") for ob in obligations if isinstance(ob, dict) and ob.get("id") == oid)
            if settled_map[oid] != status:
                fail(checks, "closure",
                     f"target.settlement records obligation {oid} as {settled_map[oid]!r} but its status is {status!r}")
    for oid in settled_map:
        if oid not in ids:
            fail(checks, "closure", f"target.settlement names unknown obligation {oid}")
    kinds = set(settled_map.get(oid) for oid in ids if oid in settled_map)
    if kinds == {"formally proved"}:
        expected_kind = "proved"
    elif kinds == {"refuted within scope"}:
        expected_kind = "refuted"
    elif kinds == {"formally proved", "refuted within scope"}:
        expected_kind = "mixed"
    else:
        expected_kind = None
    if expected_kind is not None and settlement.get("kind") != expected_kind:
        fail(checks, "closure",
             f"target.settlement.kind is {settlement.get('kind')!r} but the settled obligations give {expected_kind!r}")


def check_routes(graph, checks):
    routes = graph.get("routes", [])
    if not isinstance(routes, list):
        fail(checks, "routes", "routes is not a list")
        return []
    active = [r for r in routes if isinstance(r, dict) and r.get("status") == "active"]
    if len(active) > 3:
        fail(checks, "routes", f"{len(active)} active routes, at most 3 allowed")
    ids = []
    for route in routes:
        if not isinstance(route, dict):
            fail(checks, "routes", "a route is not an object")
            continue
        rid = route.get("id")
        if isinstance(rid, str) and rid:
            ids.append(rid)
        for field in ("rationale", "bottleneck", "failureCondition"):
            if not isinstance(route.get(field), str) or not route[field].strip():
                fail(checks, "routes", f"route {rid} has no {field}")
        if route.get("status") not in ROUTE_STATUSES:
            fail(checks, "routes", f"route {rid} has status {route.get('status')!r}")
    return ids


def check_tests(graph, route_ids, checks):
    tests = graph.get("tests", [])
    if not isinstance(tests, list):
        fail(checks, "tests", "tests is not a list")
        return
    for test in tests:
        if not isinstance(test, dict):
            fail(checks, "tests", "a test is not an object")
            continue
        tid = test.get("id")
        distinguished = test.get("routesDistinguished", [])
        if not isinstance(distinguished, list) or not distinguished:
            fail(checks, "tests", f"test {tid} names no route it distinguishes")
        for rid in distinguished:
            if rid not in route_ids:
                fail(checks, "tests", f"test {tid} names unknown route {rid}")
        outcomes = test.get("outcomes", [])
        if not isinstance(outcomes, list) or len(outcomes) < 3:
            fail(checks, "tests", f"test {tid} lists fewer than 3 outcomes")
            continue
        names = [o.get("outcome") for o in outcomes if isinstance(o, dict)]
        for required in ("inconclusive", "execution error"):
            if required not in names:
                fail(checks, "tests", f"test {tid} has no {required} outcome")
        actions = [o.get("action") for o in outcomes if isinstance(o, dict)]
        if actions and len(set(actions)) == 1:
            fail(checks, "tests", f"test {tid} sends every outcome to the same action, so it cannot change the plan")
        if any(not isinstance(o, dict) or not o.get("outcome") or not o.get("action") for o in outcomes):
            fail(checks, "tests", f"test {tid} has an outcome with no action")


def check_minimal_forbidden(graph, checks):
    # Minimal ledger only: no routes, no test contracts, no reframe record.
    # A graph carrying any of these is not a minimal-ledger graph.
    routes = graph.get("routes")
    if isinstance(routes, list) and routes:
        fail(checks, "minimal", "graph carries routes; the minimal ledger has no route controller")
    elif routes is not None and not isinstance(routes, list):
        fail(checks, "minimal", "routes is not a list")
    tests = graph.get("tests")
    if isinstance(tests, list) and tests:
        fail(checks, "minimal", "graph carries tests; the minimal ledger has no test contracts")
    elif tests is not None and not isinstance(tests, list):
        fail(checks, "minimal", "tests is not a list")
    if isinstance(graph.get("reframeOrStop"), str) and graph["reframeOrStop"].strip():
        fail(checks, "minimal",
             "graph carries reframeOrStop; the minimal ledger has no route to reframe to, a stall ends in a dead-end report")


def check_stall(graph, checks, minimal=False):
    passes = graph.get("passesWithoutObligationChange", 0)
    if not isinstance(passes, int) or isinstance(passes, bool) or passes < 0:
        fail(checks, "stall", "passesWithoutObligationChange is not a non-negative integer")
        return
    if minimal:
        # No route to rotate to: two stalled passes mean stop with a report.
        if passes >= 2 and not (isinstance(graph.get("deadEndReport"), str) and graph["deadEndReport"].strip()):
            fail(checks, "stall", "two passes changed no blocking obligation and no deadEndReport exists")
    elif passes >= 2 and not (isinstance(graph.get("reframeOrStop"), str) and graph["reframeOrStop"].strip()):
        fail(checks, "stall", "two passes changed no blocking obligation and no reframeOrStop record exists")
    total = graph.get("researchPasses")
    if total is None:
        return
    if not isinstance(total, int) or isinstance(total, bool) or total < 0:
        fail(checks, "stall", "researchPasses is not a non-negative integer")
        return
    cap = 3 if minimal else 6
    if total >= cap and not (isinstance(graph.get("deadEndReport"), str) and graph["deadEndReport"].strip()):
        fail(checks, "stall", f"researchPasses is at or over the {cap}-pass ceiling and no deadEndReport exists")


def check_resume(graph, checks):
    prior = graph.get("priorRunStatus")
    if prior is None:
        return
    if not isinstance(prior, dict):
        fail(checks, "resume", "priorRunStatus is not an object")
        return
    if prior.get("status") not in STATUSES:
        fail(checks, "resume", f"prior run status {prior.get('status')!r} is not in the fixed vocabulary")
    if prior.get("status") == "interrupted" and not prior.get("interruptedUnits"):
        fail(checks, "resume", "interrupted prior run names no interrupted units")


def check_lean(graph, checks):
    for unit in graph.get("leanUnits", []):
        if not isinstance(unit, dict):
            fail(checks, "lean", "a Lean unit is not an object")
            continue
        name = unit.get("theorem", unit.get("id", "?"))
        status = unit.get("status")
        if status not in STATUSES:
            fail(checks, "lean", f"Lean unit {name} has status {status!r}, not in the canonical status list")
            continue
        if unit.get("sorry") is True and status == "formally proved":
            fail(checks, "lean", f"Lean unit {name} contains sorry and must not read as formally proved")
        if status == "formally proved":
            evidence = unit.get("evidence") or {}
            if evidence.get("kind") == "compile only" and not unit.get("axiomAudit"):
                fail(checks, "lean", f"Lean unit {name} claims formally proved on compile alone with no axiom audit")


def main(argv):
    minimal = False
    args = list(argv[1:])
    if "--minimal" in args:
        minimal = True
        args.remove("--minimal")
    if len(args) != 1:
        print("usage: check-research-mode.py [--minimal] FILE.json")
        return 2
    path = Path(args[0])
    try:
        graph = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL load: {exc}")
        return 1
    if not isinstance(graph, dict):
        print("FAIL load: graph file is not a JSON object")
        return 1
    checks = []
    check_target(graph, checks)
    obligations = check_obligations(graph, checks)
    check_closure(graph, obligations, checks)
    if minimal:
        check_minimal_forbidden(graph, checks)
    else:
        route_ids = check_routes(graph, checks)
        check_tests(graph, route_ids, checks)
    check_stall(graph, checks, minimal=minimal)
    check_resume(graph, checks)
    check_lean(graph, checks)
    if checks:
        for line in checks:
            print(line)
        print(f"{len(checks)} check(s) failed")
        return 1
    print("PASS: research graph checks pass" + (" (minimal ledger)" if minimal else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
