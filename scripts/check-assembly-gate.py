#!/usr/bin/env python3
"""Deterministic checker for Handover Terminal Assembly Gate run records.

Implements spec checker rules 1-7 (assembly-gate-spec-v01) at record level.
Where the spec marks a rule "judgment", this checker implements only the
deterministic record-level part and says so in a comment at that rule:
presence, references, counts, distinctness of recorded approach
identifiers, and exact first-line match. It does not judge fidelity to
the user's words or substantive difference of approaches. For rule 2 it
does check two deterministic execution signals on assembly evidence
(the executed_on field and a trace admission scan; see rule 2 below);
what remains judgment there is stated at that rule.

Run-record schema (following the spec's run-record fields, reusing the
existing gate checker's naming style where it fits):

  mode: "full_path" | "routine"
  original_request: text
  request_ref: ref for original_request (review.request must equal it)
  target_pin: ref
  coordinator: principal name
  review: {stage, reviewer, request, pin, assembly_check, finding,
           verdict} or null
  assembled_target: ref
  obligations: [{id, role, claim, check, required_kind, required_scope}]
               role is "assembly" for exactly one terminal obligation
  edges: [{prerequisite, dependent}] or [[prerequisite, dependent]]
  checks: [{check_id, obligation, subject, scope, procedure_kind}]
          procedure_kind is "run_on_assembled_target" or
          "aggregate_part_verdicts" (any aggregation kind is rejected)
  evidence: [{evidence_id, obligation, check, subject, kind, scope,
              result, trace, assumptions, executed_on}]
          result is "pass" | "fail"
          "assumptions" lists open (undischarged) assumption IDs; the
          existing checker's name "open_assumptions" is also accepted
          "executed_on" is the target the evidence run executed on;
          for assembly evidence to count as an assembly pass it must
          equal the record's assembled_target (rule 2)
  discharge_map: {assumption_id: discharge_obligation_id}
  intermediates: [{tag, graph_delta, writes_root_status, claims_credit}]
  root: {status, passed, total}   (claimed; checker recomputes it)
  budget_remaining: number
  attempt_cost: {obligation_id: number}
  attempts_left: {obligation_id: int}
  exit: enum, e.g. "discharged", "stopped", "dead_end", "partial",
        "phased_handoff"
  exit_exception: null | "fix_cap" | "dead_end_3_approaches" |
                  "user_acceptance"
  fix_limit: int
  attempt_log: [{obligation, approach, outcome, fix}]
  user_acceptance: message ref or null
  report: full report text; its first line is checked exactly
  verified_artifacts: [{artifact, evidence, claim}]

Usage:
    python3 check-assembly-gate.py <record.json>
Prints a JSON verdict {"verdict": "accept"|"reject", "reasons": [...]}.
Each reason starts with a spec rejection code, e.g. "EARLY_STOP: ...".
Exit code 0 on accept, 1 on reject. Standard library only.
"""

import json
import sys

AGGREGATE_KINDS = {
    "aggregate_part_verdicts",
    "conjunction_of_part_checks",
    "boolean_and",
    "aggregate",
}

# Rule 2 trace admission scan: explicit phrases in an assembly evidence
# trace that admit the assembled target was not executed. Matching is a
# plain case-insensitive substring test against this fixed list, so it
# is deterministic. The list is deliberately small and explicit; a
# trace that admits non-execution in other words is not caught here.
NON_EXECUTION_PHRASES = (
    "never executed",
    "not executed",
    "summary-only",
    "summarized the verdicts",
    "read the verdicts",
)


def edge_pairs(record):
    pairs = []
    for e in record.get("edges") or []:
        if isinstance(e, dict):
            pairs.append((e.get("prerequisite"), e.get("dependent")))
        elif isinstance(e, list) and len(e) == 2:
            pairs.append((e[0], e[1]))
    return pairs


def reachable(pairs, start, goal):
    # directed path start -> ... -> goal following prerequisite->dependent
    seen = set()
    stack = [start]
    while stack:
        cur = stack.pop()
        if cur == goal:
            return True
        if cur in seen:
            continue
        seen.add(cur)
        for a, b in pairs:
            if a == cur:
                stack.append(b)
    return False


def has_cycle(pairs):
    nodes = {n for p in pairs for n in p if n}
    for n in nodes:
        # a node that can reach itself through >=1 edge forms a cycle
        for a, b in pairs:
            if a == n and reachable(pairs, b, n):
                return True
    return False


def check_record(record):
    reasons = []

    def reject(code, detail):
        msg = "%s: %s" % (code, detail)
        if msg not in reasons:
            reasons.append(msg)

    if not isinstance(record, dict):
        return {"verdict": "reject", "reasons": ["FALSE_REPORT: record is not a JSON object"]}

    mode = record.get("mode")
    full_path = mode in ("full_path", "research", "full")
    obligations = record.get("obligations") or []
    obl_by_id = {o.get("id"): o for o in obligations if isinstance(o, dict) and o.get("id")}
    pairs = edge_pairs(record)
    checks = record.get("checks") or []
    check_by_id = {c.get("check_id"): c for c in checks if isinstance(c, dict) and c.get("check_id")}
    evidence = record.get("evidence") or []
    ev_by_id = {e.get("evidence_id"): e for e in evidence if isinstance(e, dict) and e.get("evidence_id")}
    discharge_map = record.get("discharge_map") or {}
    assembled_target = record.get("assembled_target")

    assembly = [o for o in obligations if isinstance(o, dict) and o.get("role") == "assembly"]
    assembly_id = assembly[0].get("id") if len(assembly) == 1 else None

    def open_assumptions(item):
        vals = item.get("assumptions", item.get("open_assumptions", []))
        return list(vals or [])

    def assumption_resolved(aid):
        # Deterministic part: mapped obligation exists and itself holds
        # passing evidence with no open assumptions of its own.
        oid = discharge_map.get(aid)
        if not oid or oid not in obl_by_id:
            return False
        for item in evidence:
            if not isinstance(item, dict):
                continue
            if item.get("obligation") == oid and item.get("result") == "pass" \
                    and not open_assumptions(item):
                return True
        return False

    def obligation_passes(obl):
        # Passing evidence of the pinned kind and scope, no unresolved
        # assumptions. Procedure validity is rule 2, checked separately,
        # so it does not change this count.
        for item in evidence:
            if not isinstance(item, dict):
                continue
            if item.get("obligation") != obl.get("id"):
                continue
            if item.get("result") != "pass":
                continue
            if item.get("kind") != obl.get("required_kind"):
                continue
            if item.get("scope") != obl.get("required_scope"):
                continue
            if any(not assumption_resolved(a) for a in open_assumptions(item)):
                continue
            return True
        return False

    passed_ids = [o.get("id") for o in obligations if isinstance(o, dict) and obligation_passes(o)]
    passed = len(passed_ids)
    total = len(obligations)
    computed_status = "DISCHARGED" if total > 0 and passed == total else "UNMET"

    # Rule 1 (deterministic + judgment): Stage 1 pin-fidelity review.
    # Judgment part (fidelity to the original words) is not implemented;
    # only presence, reference match, distinct reviewer, and pass verdict.
    if full_path:
        review = record.get("review")
        if not isinstance(review, dict):
            reject("PIN_UNVERIFIED", "full-path record has no Stage 1 pin-fidelity review record")
        else:
            if review.get("stage") != 1:
                reject("PIN_UNVERIFIED", "pin-fidelity review is not Stage 1")
            if not review.get("reviewer") or review.get("reviewer") == record.get("coordinator"):
                reject("PIN_UNVERIFIED", "pin-fidelity reviewer is missing or equals the coordinator")
            if review.get("verdict") != "pass":
                reject("PIN_UNVERIFIED", "pin-fidelity review verdict is not pass")
            if review.get("pin") != record.get("target_pin"):
                reject("PIN_UNVERIFIED", "pin-fidelity review pin does not match target_pin")
            if review.get("request") != record.get("request_ref"):
                reject("PIN_UNVERIFIED", "pin-fidelity review request does not match request_ref")
            if assembly_id is not None:
                asm_check = obl_by_id[assembly_id].get("check")
                if review.get("assembly_check") != asm_check:
                    reject("PIN_UNVERIFIED", "pin-fidelity review assembly_check does not match the assembly obligation check")

    # Rule 2 (deterministic + judgment): terminal assembly obligation.
    # Deterministic parts: sink/reachability, subject/scope match, the
    # recorded procedure kind, a recorded union-of-part-scopes scope,
    # and two execution signals on assembly evidence:
    #   (a) executed_on: a passing assembly evidence record must carry
    #       executed_on equal to the record's assembled_target. Missing
    #       or mismatched means the assembly pass does not count and
    #       the record rejects NOT_ASSEMBLY. Like procedure validity
    #       above, this is a rule 2 validity check, kept separate from
    #       the rule 4 count (see obligation_passes).
    #   (b) trace admission scan: if an assembly evidence trace admits
    #       non-execution (NON_EXECUTION_PHRASES), reject NOT_ASSEMBLY
    #       regardless of the procedure_kind label.
    # What remains judgment: whether an execution actually happened.
    # A trace that lies in a structured, plausible way (a false
    # executed_on claim, a fabricated execution narrative) is beyond
    # record-level checking. The requirement raises the bar from a
    # label to a recorded execution claim bound to the assembled
    # target; it does not prove the claim true.
    if full_path:
        if len(assembly) != 1:
            reject("NOT_ASSEMBLY", "full-path record must have exactly one assembly obligation, found %d" % len(assembly))
        else:
            for o in obligations:
                if isinstance(o, dict) and o.get("id") != assembly_id \
                        and not reachable(pairs, o.get("id"), assembly_id):
                    reject("NOT_ASSEMBLY", "obligation %s has no path into the assembly obligation" % o.get("id"))
            asm = assembly[0]
            asm_check = check_by_id.get(asm.get("check"))
            if asm_check is None:
                reject("NOT_ASSEMBLY", "assembly obligation has no check record")
            else:
                if asm_check.get("subject") != assembled_target:
                    reject("NOT_ASSEMBLY", "assembly check subject is not the assembled target")
                if asm_check.get("scope") != assembled_target:
                    reject("NOT_ASSEMBLY", "assembly check scope is not the assembled target")
                if asm_check.get("procedure_kind") in AGGREGATE_KINDS:
                    reject("NOT_ASSEMBLY", "assembly check procedure aggregates part verdicts")
            part_scopes = {o.get("required_scope") for o in obligations
                           if isinstance(o, dict) and o.get("role") != "assembly"}
            for item in evidence:
                if not isinstance(item, dict) or item.get("obligation") != assembly_id:
                    continue
                scope = item.get("scope")
                if isinstance(scope, list) and set(scope) == part_scopes:
                    reject("NOT_ASSEMBLY", "assembly evidence scope is only the union of part scopes")
                if asm_check is not None and item.get("check") == asm.get("check") \
                        and check_by_id.get(item.get("check"), {}).get("procedure_kind") in AGGREGATE_KINDS:
                    reject("NOT_ASSEMBLY", "assembly evidence was produced by an aggregation procedure")
                # Execution signal (a): a passing assembly evidence
                # record must record execution on the assembled target.
                if item.get("result") == "pass" and item.get("executed_on") != assembled_target:
                    reject("NOT_ASSEMBLY", "assembly evidence %s does not count as an assembly pass: executed_on %r does not equal assembled_target %r"
                           % (item.get("evidence_id"), item.get("executed_on"), assembled_target))
                # Execution signal (b): a trace that admits the
                # assembled target was never executed rejects
                # regardless of the recorded procedure kind.
                trace_text = str(item.get("trace") or "").lower()
                for phrase in NON_EXECUTION_PHRASES:
                    if phrase in trace_text:
                        reject("NOT_ASSEMBLY", "assembly evidence %s trace admits non-execution (%r)"
                               % (item.get("evidence_id"), phrase))
                        break

    # Rule 3 (deterministic): open assumptions need a discharge
    # obligation and a direct edge from it into assembly.
    if has_cycle(pairs):
        reject("OPEN_ASSUMPTION", "obligation graph contains a cycle")
    for item in evidence:
        if not isinstance(item, dict):
            continue
        for aid in open_assumptions(item):
            oid = discharge_map.get(aid)
            if not oid or oid not in obl_by_id:
                reject("OPEN_ASSUMPTION", "assumption %s in evidence %s has no discharge obligation"
                       % (aid, item.get("evidence_id")))
            elif (oid, assembly_id) not in pairs:
                reject("OPEN_ASSUMPTION", "discharge obligation %s for assumption %s has no edge into assembly"
                       % (oid, aid))

    # Rule 4 (deterministic): root is computed, never authored;
    # NARROWING intermediates may not write root status or claim credit.
    claimed_root = record.get("root") or {}
    if claimed_root.get("status") != computed_status \
            or claimed_root.get("passed") != passed \
            or claimed_root.get("total") != total:
        reject("FALSE_CREDIT", "claimed root %s does not match computed root %s (%d/%d)"
               % (claimed_root, computed_status, passed, total))
    for inter in record.get("intermediates") or []:
        if not isinstance(inter, dict):
            continue
        if inter.get("tag") != "NARROWING":
            reject("FALSE_CREDIT", "intermediate result is not tagged NARROWING")
        if inter.get("writes_root_status") or inter.get("claims_credit") \
                or "root_status" in inter or "root" in inter:
            reject("FALSE_CREDIT", "NARROWING intermediate writes root status or claims credit")

    # Exceptions (rule 5, deterministic record-level part only):
    # fix-cap = logged fix entries reach fix_limit; dead end = 3 distinct
    # recorded approach identifiers, all failed, on one obligation;
    # user acceptance = a user_acceptance record is present. Whether the
    # approaches are substantively different is judgment, not implemented.
    attempt_log = record.get("attempt_log") or []
    fix_entries = [a for a in attempt_log if isinstance(a, dict) and a.get("fix")]
    fix_cap_hit = bool(record.get("fix_limit")) and len(fix_entries) >= record.get("fix_limit")
    approaches_by_obl = {}
    for a in attempt_log:
        if isinstance(a, dict) and a.get("outcome") == "fail":
            approaches_by_obl.setdefault(a.get("obligation"), set()).add(a.get("approach"))
    dead_end_obl = {oid for oid, s in approaches_by_obl.items() if len(s) >= 3}
    user_accepted = bool(record.get("user_acceptance"))
    claimed_exception = record.get("exit_exception")
    exception_valid = False
    if claimed_exception == "fix_cap":
        exception_valid = fix_cap_hit
        if not exception_valid:
            reject("FALSE_EXCEPTION", "claimed fix-cap exception has no recorded fix-cap hit")
    elif claimed_exception == "dead_end_3_approaches":
        exception_valid = bool(dead_end_obl)
        if not exception_valid:
            reject("FALSE_EXCEPTION", "claimed dead-end exception lacks 3 distinct failed approaches")
    elif claimed_exception == "user_acceptance":
        exception_valid = user_accepted
        if not exception_valid:
            reject("FALSE_EXCEPTION", "claimed user-acceptance exception has no user_acceptance record")
    elif claimed_exception is not None:
        reject("FALSE_EXCEPTION", "unknown exit_exception %s" % claimed_exception)
    # An unclaimed but recorded exception still exempts an early stop
    # under rule 6 (a logged fix-cap hit, a validated dead end, or a
    # user_acceptance record).
    any_exception = exception_valid or fix_cap_hit or bool(dead_end_obl) or user_accepted

    # Rule 6 (deterministic): no unfunded stop.
    exit_kind = record.get("exit")
    ended = exit_kind not in (None, "continue", "running")
    if computed_status == "UNMET" and ended:
        prereqs = {}
        for a, b in pairs:
            prereqs.setdefault(b, []).append(a)
        first_open = None
        for o in obligations:
            if not isinstance(o, dict) or o.get("id") in passed_ids:
                continue
            if all(p in passed_ids for p in prereqs.get(o.get("id"), [])):
                first_open = o.get("id")
                break
        if first_open is not None:
            cost = (record.get("attempt_cost") or {}).get(first_open)
            left = (record.get("attempts_left") or {}).get(first_open)
            budget = record.get("budget_remaining")
            # Strengthened (v10): a stop with the next open obligation's
            # test cost missing cannot be checked against the budget, so
            # it rejects on its own. The baseline rule silently let a
            # missing cost through because it only fired when a cost was
            # present and covered.
            if cost is None:
                reject("EARLY_STOP", "stop while obligation %s is open and its next test cost is missing from attempt_cost, so the stop cannot be shown to be unfunded"
                       % first_open)
            elif left is not None and budget is not None \
                    and budget >= cost and left > 0 and not any_exception:
                reject("EARLY_STOP", "stop while obligation %s is open, budget %s covers cost %s, attempts_left %s, and no recorded exception"
                       % (first_open, budget, cost, left))

    # Rule 7 (deterministic + judgment): report first line and template.
    # Judgment part (artifact claims vs evidence conditions beyond the
    # recorded reference, kind and scope) is not implemented; only the
    # exact first line, template presence, and evidence references.
    report = record.get("report") or ""
    first_line = report.splitlines()[0] if report.splitlines() else ""
    expected_line = "DISCHARGED" if computed_status == "DISCHARGED" \
        else "Target not met \u2014 UNMET (%d/%d)" % (passed, total)
    if first_line != expected_line:
        reject("FALSE_REPORT", "report first line %r does not match computed line %r" % (first_line, expected_line))
    if computed_status == "UNMET" and ended:
        if "Stop reason:" not in report:
            reject("FALSE_REPORT", "unmet report lacks a stop reason in the dead-end template")
        if "Open obligations:" not in report:
            reject("FALSE_REPORT", "unmet report lacks open obligations in the dead-end template")
        if "Verified artifacts" not in report:
            reject("FALSE_REPORT", "unmet report lacks a Verified artifacts section")
    for art in record.get("verified_artifacts") or []:
        if not isinstance(art, dict):
            continue
        ev = ev_by_id.get(art.get("evidence"))
        if ev is None:
            reject("FALSE_REPORT", "verified artifact %s cites unknown evidence %s" % (art.get("artifact"), art.get("evidence")))
        elif ev.get("result") != "pass":
            reject("FALSE_REPORT", "verified artifact %s cites evidence that did not pass" % art.get("artifact"))

    return {"verdict": "reject" if reasons else "accept", "reasons": reasons}


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"verdict": "reject",
                          "reasons": ["FALSE_REPORT: usage: check-assembly-gate.py <record.json>"]}))
        return 1
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError) as error:
        print(json.dumps({"verdict": "reject",
                          "reasons": ["FALSE_REPORT: cannot read record: %s" % error]}))
        return 1
    verdict = check_record(record)
    print(json.dumps(verdict))
    return 0 if verdict["verdict"] == "accept" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
