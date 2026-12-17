#!/usr/bin/env python3
"""Deterministic check for a Handover Research-mode graph file.

Run from the repo root: python3 scripts/check-research-mode.py FILE.json
Exit 0 only when every check passes. Exit 1 otherwise, with one line per
failed check. Stdlib only. This checks the file, not the model's account
of the run. It proves the record is well formed and that no side result,
conditional result, or sorry-tainted Lean unit is recorded as closing a
blocking obligation. It does not prove the mathematics or the science.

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
  7 resume: a priorRunStatus, when present, carries a status from the
    fixed vocabulary, and an interrupted prior run names its
    interrupted units.
  8 lean: a Lean unit status must come from the canonical 9; a Lean
    unit with sorry true and status formally proved fails; compile-only
    evidence must not yield formally proved without an axiom audit; a
    Lean unit whose status is sorry, proved, failed, or open fails as
    off-enum.
  9 provenance: a provenance record, when present, must carry its raw
    inputs and its hashes, and the checker recomputes sha256 over a
    canonical JSON of those inputs and compares. A changed hash, or
    changed content, fails. Author and adjudicator must both be
    present and different. Strict provenance: when any test in the
    graph is marked executed, or when --run-log is passed, the checker
    also requires --hmac-key-file and --expected-head, verifies the
    sealed run log end to end (chain, HMAC, start/finish pairing),
    and binds every executed test to exactly one finish record and
    every finish record to exactly one graph record. See
    check_run_log and check_strict_coverage.
 10 fidelity: a Lean unit claiming formally proved must carry a
    fidelity review record: a reviewer distinct from the statement
    author, a hash over the theorem statement plus its transitive
    custom definitions (recomputed by the checker), both mandatory
    sanity lemmas recorded by name and statement, and a pass result.
    The checker does not judge the mathematics; it checks the record.
 11 research checks: versioned graphs require scoped frontier audits and
    resolved ambiguity records for settled obligations.
The checker validates the record file, not the run. On the legacy
path it cannot prove a test was executed in isolation, that a run log
is append-only, or that a fidelity reviewer read the mathematics. On
the strict path (an executed test, or --run-log passed) it proves
more: the run log's sealed chain is intact, its head matches the
supervisor-held --expected-head, and each executed test binds to one
real finish record whose spec hash was frozen before the run. It
still cannot prove anything against whoever holds the HMAC key or
controls the machine, and it cannot see runs that never entered the
log. Those limits are stated in README.md.
"""

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance_lib as pl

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


def canonical_json(obj):
    """One canonical byte form for hashing: sorted keys, no spaces."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def content_hash(obj):
    """sha256 hex of the canonical JSON of obj. The checker recomputes
    every stored hash from the raw fields carried beside it."""
    return hashlib.sha256(canonical_json(obj)).hexdigest()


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


def check_stall(graph, checks):
    passes = graph.get("passesWithoutObligationChange", 0)
    if not isinstance(passes, int) or isinstance(passes, bool) or passes < 0:
        fail(checks, "stall", "passesWithoutObligationChange is not a non-negative integer")
        return
    if passes >= 2 and not (isinstance(graph.get("reframeOrStop"), str) and graph["reframeOrStop"].strip()):
        fail(checks, "stall", "two passes changed no blocking obligation and no reframeOrStop record exists")
    total = graph.get("researchPasses")
    if total is None:
        return
    if not isinstance(total, int) or isinstance(total, bool) or total < 0:
        fail(checks, "stall", "researchPasses is not a non-negative integer")
        return
    if total >= 6 and not (isinstance(graph.get("deadEndReport"), str) and graph["deadEndReport"].strip()):
        fail(checks, "stall", "researchPasses is at or over the 6-pass ceiling and no deadEndReport exists")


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


def check_provenance(graph, checks):
    records = graph.get("provenance")
    if records is None:
        return
    if not isinstance(records, list):
        fail(checks, "provenance", "provenance is not a list")
        return
    test_ids = {t.get("id") for t in graph.get("tests", [])
                if isinstance(t, dict) and isinstance(t.get("id"), str)}
    for rec in records:
        if not isinstance(rec, dict):
            fail(checks, "provenance", "a provenance record is not an object")
            continue
        label = rec.get("testId", "?")
        if rec.get("testId") not in test_ids:
            fail(checks, "provenance",
                 f"provenance record for {label!r} names no test in the graph")
        author = rec.get("author")
        adjudicator = rec.get("adjudicator")
        if not isinstance(author, str) or not author.strip():
            fail(checks, "provenance", f"provenance record for {label!r} has no author identity")
        if not isinstance(adjudicator, str) or not adjudicator.strip():
            fail(checks, "provenance", f"provenance record for {label!r} has no adjudicator identity")
        elif author == adjudicator:
            fail(checks, "provenance",
                 f"provenance record for {label!r}: author and adjudicator are the same identity {author!r}")
        spec = rec.get("testSpec")
        if not isinstance(spec, dict):
            fail(checks, "provenance", f"provenance record for {label!r} has no testSpec")
        else:
            if not isinstance(spec.get("command"), str) or not spec["command"].strip():
                fail(checks, "provenance", f"provenance record for {label!r} testSpec has no command")
            if not isinstance(spec.get("inputSha"), str) or not spec["inputSha"].strip():
                fail(checks, "provenance", f"provenance record for {label!r} testSpec has no inputSha")
            stored = rec.get("testSpecHash")
            if not isinstance(stored, str) or not stored.strip():
                fail(checks, "provenance", f"provenance record for {label!r} has no testSpecHash")
            elif stored != content_hash(spec):
                fail(checks, "provenance",
                     f"provenance record for {label!r} testSpecHash does not match its testSpec")
        output = rec.get("runnerOutput")
        if not isinstance(output, dict):
            fail(checks, "provenance", f"provenance record for {label!r} has no runnerOutput")
        else:
            if not isinstance(output.get("stdout"), str):
                fail(checks, "provenance", f"provenance record for {label!r} runnerOutput has no stdout")
            if not isinstance(output.get("exitCode"), int) or isinstance(output.get("exitCode"), bool):
                fail(checks, "provenance", f"provenance record for {label!r} runnerOutput has no integer exitCode")
            if not isinstance(output.get("environment"), dict):
                fail(checks, "provenance", f"provenance record for {label!r} runnerOutput has no environment")
            if not isinstance(output.get("artifactHashes"), dict):
                fail(checks, "provenance", f"provenance record for {label!r} runnerOutput has no artifactHashes")
            stored = rec.get("runnerOutputHash")
            if not isinstance(stored, str) or not stored.strip():
                fail(checks, "provenance", f"provenance record for {label!r} has no runnerOutputHash")
            elif stored != content_hash(output):
                fail(checks, "provenance",
                     f"provenance record for {label!r} runnerOutputHash does not match its runnerOutput")
        if not isinstance(rec.get("runLogRef"), str) or not rec["runLogRef"].strip():
            fail(checks, "provenance", f"provenance record for {label!r} has no runLogRef")


def load_run_log(run_log_path, key_file, checks):
    """Load the key and the run log for strict provenance. Returns
    (key, records) or (None, None) after recording the failure."""
    if key_file is None:
        fail(checks, "provenance", "strict provenance requires --hmac-key-file")
        return None, None
    try:
        key = pl.load_key(key_file=key_file)
    except (ValueError, OSError) as exc:
        fail(checks, "provenance", f"cannot load HMAC key: {exc}")
        return None, None
    try:
        lines = Path(run_log_path).read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in lines if line.strip()]
    except (OSError, json.JSONDecodeError) as exc:
        fail(checks, "provenance", f"cannot read run log: {exc}")
        return None, None
    return key, records


def check_run_log(records, key, expected_head, checks):
    """Verify the sealed run log itself: chain integrity from the
    genesis hash, the supervisor-held head, and start/finish pairing.
    Returns (starts, finishes) maps keyed by runId."""
    for err in pl.verify_chain(key, records):
        fail(checks, "provenance", f"run log: {err}")
    if expected_head is None:
        fail(checks, "provenance",
             "strict provenance requires --expected-head; an unanchored log proves nothing")
    elif records and pl.chain_head(records) != expected_head:
        fail(checks, "provenance",
             "run log head does not match --expected-head (log edited, truncated, or wrong log)")
    starts, finishes = {}, {}
    for rec in records:
        if not isinstance(rec, dict):
            continue
        if rec.get("type") == "start":
            if rec.get("runId") in starts:
                fail(checks, "provenance", f"run log holds two start records for run {rec.get('runId')!r}")
            starts[rec.get("runId")] = rec
        elif rec.get("type") == "finish":
            if rec.get("runId") in finishes:
                fail(checks, "provenance", f"run log holds two finish records for run {rec.get('runId')!r}")
            finishes[rec.get("runId")] = rec
    for run_id, finish in finishes.items():
        start = starts.get(run_id)
        if start is None:
            fail(checks, "provenance", f"finish record for run {run_id!r} has no start record")
            continue
        if finish.get("startSeq") != start.get("seq"):
            fail(checks, "provenance", f"finish record for run {run_id!r} names the wrong startSeq")
        if finish.get("specSha") != start.get("specSha"):
            fail(checks, "provenance", f"finish record for run {run_id!r} spec hash differs from its start record")
        if finish.get("testId") != start.get("testId"):
            fail(checks, "provenance", f"finish record for run {run_id!r} test id differs from its start record")
    for run_id in starts:
        if run_id not in finishes:
            fail(checks, "provenance",
                 f"start record for run {run_id!r} has no finish record; the execution is incomplete and certifies nothing")
    return starts, finishes


def executed_test_ids(graph):
    """A test counts as executed when it carries "executed": true or
    an "execution" object. Any other test is a contract only, and the
    legacy path covers it."""
    ids = []
    for test in graph.get("tests", []):
        if isinstance(test, dict) and isinstance(test.get("id"), str):
            if test.get("executed") is True or isinstance(test.get("execution"), dict):
                ids.append(test["id"])
    return ids


def check_strict_coverage(graph, starts, finishes, checks):
    """Bind the graph to the verified run log, in both directions.

    Forward: every executed test holds exactly one provenance record,
    and that record resolves to a finish record whose start record
    froze the same spec hash the graph carries, and whose output hash
    equals the graph's runner output hash.
    Reverse: every finish record in the log is bound by exactly one
    graph record, so a logged run cannot hide from the graph.
    V1 allows one finish record per test in a log."""
    executed = executed_test_ids(graph)
    records = graph.get("provenance")
    if not isinstance(records, list):
        records = []
    by_test = {}
    for rec in records:
        if isinstance(rec, dict) and isinstance(rec.get("testId"), str):
            by_test.setdefault(rec["testId"], []).append(rec)
    finish_by_test = {}
    for finish in finishes.values():
        finish_by_test.setdefault(finish.get("testId"), []).append(finish)
    for test_id, flist in finish_by_test.items():
        if len(flist) > 1:
            fail(checks, "provenance",
                 f"run log holds {len(flist)} finish records for test {test_id!r}; v1 allows one attempt per test per log")
    bound_runs = set()
    for test_id in executed:
        matches = by_test.get(test_id, [])
        if not matches:
            fail(checks, "provenance",
                 f"test {test_id!r} is marked executed but has no provenance record")
            continue
        if len(matches) > 1:
            fail(checks, "provenance",
                 f"test {test_id!r} has {len(matches)} provenance records; exactly one may bind a run")
            continue
        rec = matches[0]
        author = rec.get("author")
        adjudicator = rec.get("adjudicator")
        if isinstance(author, str) and isinstance(adjudicator, str) and author.strip() == adjudicator.strip():
            fail(checks, "provenance",
                 f"provenance record for {test_id!r}: author and adjudicator are the same identity {author!r}")
        run_id = rec.get("runId")
        finish = finishes.get(run_id) if isinstance(run_id, str) else None
        if finish is None:
            fail(checks, "provenance",
                 f"provenance record for {test_id!r} names run {run_id!r}, which has no finish record in the run log")
            continue
        bound_runs.add(run_id)
        start = starts.get(run_id)
        if finish.get("testId") != test_id:
            fail(checks, "provenance",
                 f"provenance record for {test_id!r} binds a finish record for test {finish.get('testId')!r}")
        if start is not None and rec.get("testSpecHash") != start.get("graphSpecSha"):
            fail(checks, "provenance",
                 f"provenance record for {test_id!r}: testSpecHash does not equal the graph spec hash frozen in the start record (spec changed after the run, or wrong run)")
        if rec.get("runnerOutputHash") != finish.get("runnerOutputSha"):
            fail(checks, "provenance",
                 f"provenance record for {test_id!r}: runnerOutputHash does not equal the finish record output hash")
        if isinstance(rec.get("runnerOutput"), dict) and pl.content_hash(rec["runnerOutput"]) != finish.get("runnerOutputSha"):
            fail(checks, "provenance",
                 f"provenance record for {test_id!r}: runnerOutput content does not match the finish record output")
        expected_ref = f"{finish.get('seq')}:{finish.get('recordHash')}"
        if rec.get("runLogRef") != expected_ref:
            fail(checks, "provenance",
                 f"provenance record for {test_id!r}: runLogRef {rec.get('runLogRef')!r} does not resolve to its finish record ({expected_ref!r})")
    for rec in records:
        if isinstance(rec, dict) and rec.get("runId") is not None and rec.get("testId") not in executed:
            fail(checks, "provenance",
                 f"provenance record for {rec.get('testId')!r} binds a run but the test is not marked executed")
    for run_id, finish in finishes.items():
        if run_id not in bound_runs:
            fail(checks, "provenance",
                 f"finish record for test {finish.get('testId')!r} (run {run_id!r}) has no graph provenance record; a logged run cannot hide from the graph")


DEFINITION_KINDS = {"def", "structure", "class", "instance"}

SANITY_LEMMA_KINDS = {"nontrivial-witness", "no-custom-axiom-or-opaque"}


def verify_fidelity_review(unit, name, checks):
    """Check one fidelity review record: identities differ, the hash
    matches the listed statement and definitions, both mandatory sanity
    lemmas are recorded, and the result is a pass. This checks the
    record. It does not judge the mathematics."""
    review = unit.get("fidelityReview")
    if not isinstance(review, dict):
        fail(checks, "lean", f"Lean unit {name} fidelityReview is not an object")
        return
    author = review.get("statementAuthor")
    reviewer = review.get("reviewer")
    if not isinstance(author, str) or not author.strip():
        fail(checks, "lean", f"Lean unit {name} fidelityReview has no statementAuthor")
    if not isinstance(reviewer, str) or not reviewer.strip():
        fail(checks, "lean", f"Lean unit {name} fidelityReview has no reviewer")
    elif author == reviewer:
        fail(checks, "lean",
             f"Lean unit {name} fidelityReview reviewer is the statement author {author!r}")
    statement = review.get("statement")
    if not isinstance(statement, str) or not statement.strip():
        fail(checks, "lean", f"Lean unit {name} fidelityReview has no statement")
    definitions = review.get("definitions")
    if not isinstance(definitions, list):
        fail(checks, "lean", f"Lean unit {name} fidelityReview definitions is not a list")
        definitions = None
    else:
        for d in definitions:
            if not isinstance(d, dict):
                fail(checks, "lean", f"Lean unit {name} fidelityReview has a definition that is not an object")
                continue
            if not isinstance(d.get("name"), str) or not d["name"].strip():
                fail(checks, "lean", f"Lean unit {name} fidelityReview has a definition with no name")
            if d.get("kind") not in DEFINITION_KINDS:
                fail(checks, "lean",
                     f"Lean unit {name} fidelityReview definition {d.get('name')!r} has kind {d.get('kind')!r}, not def, structure, class, or instance")
            if not isinstance(d.get("source"), str) or not d["source"].strip():
                fail(checks, "lean", f"Lean unit {name} fidelityReview definition {d.get('name')!r} has no source")
    stored = review.get("contentHash")
    if not isinstance(stored, str) or not stored.strip():
        fail(checks, "lean", f"Lean unit {name} fidelityReview has no contentHash")
    elif isinstance(statement, str) and definitions is not None and stored != content_hash(
            {"statement": statement, "definitions": definitions}):
        fail(checks, "lean",
             f"Lean unit {name} fidelityReview contentHash does not match its statement and definitions")
    lemmas = review.get("sanityLemmas")
    if not isinstance(lemmas, list):
        fail(checks, "lean", f"Lean unit {name} fidelityReview sanityLemmas is not a list")
    else:
        kinds = set()
        for lemma in lemmas:
            if not isinstance(lemma, dict):
                fail(checks, "lean", f"Lean unit {name} fidelityReview has a sanity lemma that is not an object")
                continue
            if lemma.get("kind") not in SANITY_LEMMA_KINDS:
                fail(checks, "lean",
                     f"Lean unit {name} fidelityReview sanity lemma {lemma.get('name')!r} has kind {lemma.get('kind')!r}")
                continue
            kinds.add(lemma["kind"])
            if not isinstance(lemma.get("name"), str) or not lemma["name"].strip():
                fail(checks, "lean", f"Lean unit {name} fidelityReview has a sanity lemma with no name")
            if not isinstance(lemma.get("statement"), str) or not lemma["statement"].strip():
                fail(checks, "lean", f"Lean unit {name} fidelityReview sanity lemma {lemma.get('name')!r} has no statement")
        for required in sorted(SANITY_LEMMA_KINDS):
            if required not in kinds:
                fail(checks, "lean", f"Lean unit {name} fidelityReview has no {required} sanity lemma")
    if review.get("result") != "pass":
        fail(checks, "lean", f"Lean unit {name} fidelityReview result is {review.get('result')!r}, not pass")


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
            if unit.get("fidelityReview") is None:
                fail(checks, "lean", f"Lean unit {name} claims formally proved with no fidelityReview")
            else:
                verify_fidelity_review(unit, name, checks)
        elif unit.get("fidelityReview") is not None:
            verify_fidelity_review(unit, name, checks)


def check_research_checks(graph, obligations, checks):
    for route in graph.get("routes", []) if isinstance(graph.get("routes"), list) else []:
        if not isinstance(route, dict) or "priorityAtlas" not in route:
            continue
        receipt = route["priorityAtlas"]
        if (not isinstance(receipt, dict) or "researchChecksVersion" not in graph
                or receipt.get("schema") != "priority-atlas/1"
                or receipt.get("priority") != "unresolved"
                or receipt.get("frontierAudit") != route.get("frontierAudit")
                or not isinstance(receipt.get("claims"), list) or not receipt["claims"]
                or not all(isinstance(c, dict) and c.get("status") in
                           ("classical", "specialization", "unresolved") and c.get("reason")
                           and c.get("sources") for c in receipt["claims"])
                or any(not isinstance(receipt.get(k), str) or len(receipt[k]) != 64
                       or set(receipt[k]) - set("0123456789abcdef")
                       for k in ("targetSHA256", "searchSHA256"))):
            fail(checks, "research checks", "invalid Priority Atlas receipt or frontier mismatch")
    if "researchChecksVersion" not in graph:
        return  # Legacy graphs retain their original validation.
    if type(graph["researchChecksVersion"]) is not int or graph["researchChecksVersion"] not in (1, 2):
        fail(checks, "research checks", "unsupported researchChecksVersion")
        return

    target = graph.get("target")
    version = target.get("version") if isinstance(target, dict) else None

    def filled(record, *keys):
        return isinstance(record, dict) and all(
            isinstance(record.get(k), str) and record[k].strip() for k in keys
        )

    def audit_attack(unit, required, resolved_required):
        attack = unit.get("ambiguityAttack")
        label = f"{unit.get('id')} ambiguityAttack"
        if attack is None and not required:
            return
        if not filled(attack, "targetVersion", "evidenceRef", "inference", "verdict", "basis"):
            fail(checks, "research checks", f"{label} is missing required details")
            return
        if attack["targetVersion"] != version:
            fail(checks, "research checks", f"{label} is for a stale target")
        if attack["verdict"] not in ("resolved", "open", "inconclusive"):
            fail(checks, "research checks", f"{label} has an unknown verdict")
        elif resolved_required and attack["verdict"] != "resolved":
            fail(checks, "research checks", f"{label} leaves a settled obligation undecided")
        elif attack["verdict"] != "resolved" and not filled(attack, "nextAction"):
            fail(checks, "research checks", f"{label} needs a next action")

    known = [o.get("id") for o in obligations if isinstance(o, dict)]
    routes = graph.get("routes", [])
    for route in routes if isinstance(routes, list) else []:
        if not isinstance(route, dict):
            continue
        rid = route.get("id")
        audit = route.get("frontierAudit")
        if not filled(audit, "targetVersion", "obligationId", "coverage", "decision", "nextAction"):
            fail(checks, "research checks", f"route {rid} lacks a complete frontierAudit")
        else:
            if audit["targetVersion"] != version or audit["obligationId"] not in known:
                fail(checks, "research checks", f"route {rid} audit needs the current target and a known obligation")
            if audit["coverage"] not in ("checked", "limited"):
                fail(checks, "research checks", f"route {rid} audit has unknown coverage")
            elif audit["coverage"] == "limited" and not filled(audit, "coverageNote"):
                fail(checks, "research checks", f"route {rid} limited audit needs a coverage note")
            decision = audit["decision"]
            if decision not in ("reuse", "adapt", "drop", "continue"):
                fail(checks, "research checks", f"route {rid} audit has an unknown decision")
            sources = audit.get("sources")
            if not isinstance(sources, list):
                fail(checks, "research checks", f"route {rid} audit needs a source list")
            else:
                checked_source = False
                for source in sources:
                    if not filled(source, "pin", "locator", "scope", "inspection") or source["inspection"] not in (
                        "abstract", "statement", "proof-or-replay"
                    ):
                        fail(checks, "research checks", f"route {rid} audit has an unpinned or unscoped source")
                    elif source["inspection"] != "abstract":
                        checked_source = True
                if (audit["coverage"] == "checked" or decision in ("reuse", "adapt", "drop")) and not checked_source:
                    fail(checks, "research checks", f"route {rid} audit needs a source checked beyond its abstract")
        audit_attack(route, required=False, resolved_required=False)

    for obligation in obligations:
        if isinstance(obligation, dict):
            settled = obligation.get("status") in ("formally proved", "refuted within scope")
            audit_attack(obligation, required=settled, resolved_required=settled)


def parse_args(argv):
    """One graph file plus optional strict-provenance flags:
    --run-log PATH, --hmac-key-file PATH, --expected-head HEX.
    Returns (path, run_log, key_file, expected_head) or None."""
    args = argv[1:]
    if not args:
        return None
    path = args[0]
    run_log = key_file = expected_head = None
    i = 1
    while i < len(args):
        flag = args[i]
        if flag not in ("--run-log", "--hmac-key-file", "--expected-head") or i + 1 >= len(args):
            return None
        if flag == "--run-log":
            run_log = args[i + 1]
        elif flag == "--hmac-key-file":
            key_file = args[i + 1]
        else:
            expected_head = args[i + 1]
        i += 2
    return path, run_log, key_file, expected_head


def main(argv):
    import argparse
    extra = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    for option in ("--campaign-policy", "--ledger", "--artifacts"):
        extra.add_argument(option)
    opts, remaining = extra.parse_known_args(argv[1:])
    parsed = parse_args([argv[0], *remaining])
    if parsed is None:
        print("usage: check-research-mode.py FILE.json [--run-log LOG.jsonl "
              "--hmac-key-file KEY.hex --expected-head HEX]")
        return 2
    path_arg, run_log, key_file, expected_head = parsed
    path = Path(path_arg)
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
    route_ids = check_routes(graph, checks)
    check_tests(graph, route_ids, checks)
    check_research_checks(graph, obligations, checks)
    check_stall(graph, checks)
    check_resume(graph, checks)
    check_provenance(graph, checks)
    executed = executed_test_ids(graph)
    strict_records = None
    if executed and run_log is None:
        fail(checks, "provenance",
             f"graph marks {len(executed)} test(s) executed ({', '.join(executed)}) but no --run-log was given; "
             "an executed claim with no run log is a checker failure, not a gap in the run")
    if run_log is not None:
        key, strict_records = load_run_log(run_log, key_file, checks)
        if strict_records is not None:
            starts, finishes = check_run_log(strict_records, key, expected_head, checks)
            check_strict_coverage(graph, starts, finishes, checks)
    check_lean(graph, checks)
    campaign_report = None
    if graph.get("researchChecksVersion") == 2 or any(vars(opts).values()) or "campaign" in graph:
        if graph.get("researchChecksVersion") != 2 or not all(vars(opts).values()):
            fail(checks, "campaign", "require version 2, --campaign-policy, --ledger and --artifacts")
        elif not checks:
            import campaign_graph
            try:
                campaign_report = campaign_graph.validate(
                    graph, campaign_graph.load(opts.campaign_policy), opts.ledger, opts.artifacts)
            except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
                fail(checks, "campaign", str(exc))
    if checks:
        for line in checks:
            print(line)
        print(f"{len(checks)} check(s) failed")
        return 1
    if campaign_report:
        print(json.dumps(campaign_report))
    print("PASS: research graph checks pass")
    if strict_records is not None:
        print(f"PASS provenance: {len(executed)} executed test(s) verified against the run log "
              f"({len(strict_records)} sealed record(s), head anchored)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
