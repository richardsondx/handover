#!/usr/bin/env python3
"""Deterministic checker for Handover adaptive acceptance gate records, v2.

v2 keeps every v1 rule and adds two rules from verification-report-v01:

- Gap 1: a status_claim may not add scope terms. The checker builds the
  allowed scope vocabulary from the pinned target clause texts plus the
  evidence scope_limit strings, tokenizes the claim, drops stopwords and
  the controlled cap phrases, and rejects when a claim content token
  appears in no clause text and no scope_limit. This catches added scope
  terms only; it does not judge paraphrase.
- Gap 2: routine overhead is read from record content, not from the
  carries_research_machinery flag alone. A routine record rejects when
  it holds history nodes, a present substance review, or a check method
  or history node field that marks research workflow. The flag stays as
  an additional reject.

Usage:
    python3 check-acceptance-gate-v2.py <record.json>
    python3 check-acceptance-gate-v2.py --selftest

Prints a JSON verdict {"verdict": "accept"|"reject", "reasons": [...]}.
Exit code 0 on accept, 1 on reject. Standard library only.
"""

import json
import re
import sys

TOP_FIELDS = [
    "task_type", "target", "obligations", "checks", "evidence",
    "status_claim", "acceptance", "history_nodes",
    "carries_research_machinery",
]
TARGET_FIELDS = ["version", "digest", "clauses"]
CLAUSE_FIELDS = ["clause_id", "text", "quantifiers", "assumptions"]
OBLIGATION_FIELDS = [
    "obligation_id", "clause_id", "exact_claim", "quantifiers",
    "assumptions", "dependencies",
]
CHECK_FIELDS = ["check_id", "obligation_id", "method", "outcomes"]
OUTCOME_FIELDS = ["result_predicate", "effect", "next_action"]
EVIDENCE_FIELDS = [
    "evidence_id", "check_id", "target_version", "target_digest",
    "evidence_kind", "scope_limit", "open_assumptions", "result",
    "matched_outcome",
]
ACCEPTANCE_FIELDS = ["formal_correctness", "substance_review", "observed_state"]
SUBSTANCE_FIELDS = ["present", "reviewer_distinct_from_author"]
HISTORY_FIELDS = ["node_id", "attempt_key", "disposition", "support_attempt_keys"]

# Strongest wording each evidence kind permits in a status claim.
CAP_PHRASES = {
    "numerical_probe": ["observed on"],
    "model_vote": ["models agreed"],
    "schema_pass": ["structurally valid"],
    "software_test": ["passed specified tests"],
    "lean_kernel_axiom": ["proved exact"],
    "human_observation": ["witnessed"],
}
ALL_CAP_PHRASES = sorted({p for phrases in CAP_PHRASES.values() for p in phrases})

# Gap 1: words that carry no scope. Function words plus status boilerplate
# (completion markers and assumption-state words). A claim content token is
# any token left after these words and the cap phrases are dropped.
STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "for", "with", "without", "in",
    "on", "at", "by", "to", "from", "is", "are", "was", "were", "be",
    "been", "it", "its", "this", "that", "these", "those", "as", "per",
    "no", "not", "none", "open", "assumption", "assumptions", "complete",
    "completed", "claim", "claims", "status",
}

# Gap 2: substrings that mark research workflow in a check method or a
# history node field.
RESEARCH_MARKERS = (
    "research", "lean", "axiom", "conjecture", "theorem", "sieve",
)


def scope_token(token):
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        token = token[:-1]
    return token


def scope_tokens(text):
    return [scope_token(t) for t in re.findall(r"[a-z0-9]+", str(text).lower())]


STOPWORD_TOKENS = {scope_token(w) for w in STOPWORDS}


def missing(obj, fields):
    if not isinstance(obj, dict):
        return list(fields)
    return [f for f in fields if f not in obj]


def check_record(record):
    reasons = []

    def reject(reason):
        if reason not in reasons:
            reasons.append(reason)

    if not isinstance(record, dict):
        return {"verdict": "reject", "reasons": ["record is not a JSON object"]}

    for field in missing(record, TOP_FIELDS):
        reject("missing required field: %s" % field)
    if reasons:
        return {"verdict": "reject", "reasons": reasons}

    task_type = record["task_type"]
    if task_type not in ("routine", "research"):
        reject("task_type must be 'routine' or 'research'")

    target = record["target"]
    for field in missing(target, TARGET_FIELDS):
        reject("missing required field: target.%s" % field)
    clauses = {}
    if isinstance(target, dict) and isinstance(target.get("clauses"), list):
        for clause in target["clauses"]:
            for field in missing(clause, CLAUSE_FIELDS):
                reject("missing required field: clause.%s" % field)
            if isinstance(clause, dict) and "clause_id" in clause:
                clauses[clause["clause_id"]] = clause

    obligations = record["obligations"] if isinstance(record["obligations"], list) else []
    if not isinstance(record["obligations"], list):
        reject("obligations must be a list")
    obligation_ids = []
    for obligation in obligations:
        for field in missing(obligation, OBLIGATION_FIELDS):
            reject("missing required field: obligation.%s" % field)
        if not isinstance(obligation, dict):
            continue
        oid = obligation.get("obligation_id")
        if oid is not None:
            obligation_ids.append(oid)
        clause = clauses.get(obligation.get("clause_id"))
        if clause is None:
            reject("obligation %s references unknown clause %s"
                   % (oid, obligation.get("clause_id")))
        elif obligation.get("quantifiers") != clause.get("quantifiers"):
            reject("obligation %s quantifiers do not match clause %s quantifiers"
                   % (oid, obligation.get("clause_id")))
        for dep in obligation.get("dependencies") or []:
            if dep not in obligation_ids and dep not in [
                    o.get("obligation_id") for o in obligations if isinstance(o, dict)]:
                reject("obligation %s has unknown dependency %s" % (oid, dep))

    checks = record["checks"] if isinstance(record["checks"], list) else []
    if not isinstance(record["checks"], list):
        reject("checks must be a list")
    checks_by_id = {}
    checks_by_obligation = {}
    for check in checks:
        for field in missing(check, CHECK_FIELDS):
            reject("missing required field: check.%s" % field)
        if not isinstance(check, dict):
            continue
        if "check_id" in check:
            checks_by_id[check["check_id"]] = check
        checks_by_obligation.setdefault(check.get("obligation_id"), []).append(check)
        outcomes = check.get("outcomes")
        if not isinstance(outcomes, list) or not outcomes:
            reject("check %s has no outcomes" % check.get("check_id"))
            continue
        has_fallback = False
        next_actions = []
        for outcome in outcomes:
            for field in missing(outcome, OUTCOME_FIELDS):
                reject("missing required field: check %s outcome.%s"
                       % (check.get("check_id"), field))
            if not isinstance(outcome, dict):
                continue
            if outcome.get("effect") == "inconclusive" or \
                    "inconclusive" in str(outcome.get("result_predicate", "")):
                has_fallback = True
            if "next_action" in outcome:
                next_actions.append(outcome["next_action"])
        if not has_fallback:
            reject("check %s lacks an inconclusive fallback outcome"
                   % check.get("check_id"))
        if len(next_actions) > 1 and len(set(next_actions)) == 1:
            reject("check %s has identical next_action for every outcome"
                   % check.get("check_id"))

    for oid in obligation_ids:
        count = len(checks_by_obligation.get(oid, []))
        if count != 1:
            reject("obligation %s has %d checks, requires exactly one" % (oid, count))

    evidence = record["evidence"] if isinstance(record["evidence"], list) else []
    if not isinstance(record["evidence"], list):
        reject("evidence must be a list")
    evidence_kinds = []
    obligations_with_evidence = set()
    for item in evidence:
        for field in missing(item, EVIDENCE_FIELDS):
            reject("missing required field: evidence.%s" % field)
        if not isinstance(item, dict):
            continue
        evidence_kinds.append(item.get("evidence_kind"))
        if isinstance(target, dict):
            if item.get("target_version") != target.get("version") or \
                    item.get("target_digest") != target.get("digest"):
                reject("evidence %s is stale: target version or digest differs "
                       "from the pinned target" % item.get("evidence_id"))
        check = checks_by_id.get(item.get("check_id"))
        if check is None:
            reject("evidence %s references unknown check %s"
                   % (item.get("evidence_id"), item.get("check_id")))
        else:
            predicates = [o.get("result_predicate") for o in check.get("outcomes", [])
                          if isinstance(o, dict)]
            if item.get("matched_outcome") not in predicates:
                reject("evidence %s matched_outcome %s is not a declared outcome "
                       "of check %s" % (item.get("evidence_id"),
                                        item.get("matched_outcome"),
                                        item.get("check_id")))
            obligations_with_evidence.add(check.get("obligation_id"))

    # Status caps: the claim may not use wording stronger than its evidence.
    claim = record["status_claim"]
    if not isinstance(claim, str):
        reject("status_claim must be a string")
        claim = ""
    claim_l = claim.lower()
    allowed_phrases = []
    for kind in evidence_kinds:
        allowed_phrases.extend(CAP_PHRASES.get(kind, []))
    for phrase in ALL_CAP_PHRASES:
        if phrase in claim_l and phrase not in allowed_phrases:
            reject("status_claim uses '%s' but no evidence of that kind is present"
                   % phrase)
    if "proved" in claim_l and "proved exact" not in allowed_phrases:
        reject("status_claim claims proof without lean_kernel_axiom evidence")
    if "proved exact" in claim_l:
        lean_items = [e for e in evidence if isinstance(e, dict)
                      and e.get("evidence_kind") == "lean_kernel_axiom"]
        if any(e.get("open_assumptions") for e in lean_items):
            reject("status_claim claims 'proved exact' while lean evidence "
                   "has open assumptions")

    # Gap 1: the claim may not add scope terms past the pinned target
    # clauses and the evidence scope_limit strings.
    scope_vocab = set()
    if isinstance(target, dict):
        for clause in target.get("clauses") or []:
            if isinstance(clause, dict):
                scope_vocab.update(scope_tokens(clause.get("text", "")))
    for item in evidence:
        if isinstance(item, dict):
            scope_vocab.update(scope_tokens(item.get("scope_limit", "")))
    claim_scope_text = claim_l
    for phrase in sorted(ALL_CAP_PHRASES, key=len, reverse=True):
        claim_scope_text = claim_scope_text.replace(phrase, " ")
    added_terms = []
    for token in scope_tokens(claim_scope_text):
        if token in STOPWORD_TOKENS or token in scope_vocab:
            continue
        if token not in added_terms:
            added_terms.append(token)
    if added_terms:
        reject("status_claim adds scope term(s) outside the pinned target "
               "clauses and evidence scope_limit: %s" % ", ".join(added_terms))

    completion = ("complete" in claim_l) or ("proved" in claim_l)

    if completion:
        covered_clauses = {o.get("clause_id") for o in obligations
                           if isinstance(o, dict)}
        for clause_id in clauses:
            if clause_id not in covered_clauses:
                reject("completion claimed but clause %s has no obligation"
                       % clause_id)
        for oid in obligation_ids:
            if oid not in obligations_with_evidence:
                reject("completion claimed but obligation %s has no evidence" % oid)

    acceptance = record["acceptance"]
    for field in missing(acceptance, ACCEPTANCE_FIELDS):
        reject("missing required field: acceptance.%s" % field)
    substance = acceptance.get("substance_review") if isinstance(acceptance, dict) else None
    for field in missing(substance, SUBSTANCE_FIELDS):
        reject("missing required field: acceptance.substance_review.%s" % field)

    if completion and task_type == "research":
        if not (isinstance(substance, dict) and substance.get("present")
                and substance.get("reviewer_distinct_from_author")):
            reject("research completion lacks independent substance review")
    if completion and task_type == "routine":
        if not (isinstance(acceptance, dict) and acceptance.get("observed_state") is True):
            reject("routine completion lacks observed task state")

    if task_type == "routine" and (completion or
            isinstance(acceptance, dict) and acceptance.get("observed_state") is True):
        if not evidence or not obligations:
            reject("missing routine observations")
        for item in evidence:
            if not isinstance(item, dict):
                continue
            check = checks_by_id.get(item.get("check_id"), {})
            expected = check.get("expected_result")
            matches = [o for o in check.get("outcomes", []) if isinstance(o, dict)
                       and o.get("result_predicate") == item.get("matched_outcome")]
            if (not isinstance(expected, str) or not expected.strip()
                    or item.get("result") != expected or item.get("open_assumptions")
                    or len(matches) != 1 or matches[0].get("effect") != "proves"):
                reject("routine result does not prove the pinned expected result")
        for oid in obligation_ids:
            if oid not in obligations_with_evidence:
                reject("missing routine observation for %s" % oid)

    history = record["history_nodes"] if isinstance(record["history_nodes"], list) else []
    if not isinstance(record["history_nodes"], list):
        reject("history_nodes must be a list")
    refuted_keys = set()
    for node in history:
        for field in missing(node, HISTORY_FIELDS):
            reject("missing required field: history node.%s" % field)
        if isinstance(node, dict) and node.get("disposition") == "refuted":
            refuted_keys.add(node.get("attempt_key"))
    for node in history:
        if not isinstance(node, dict) or node.get("disposition") != "accepted":
            continue
        if node.get("attempt_key") in refuted_keys:
            reject("accepted history node %s revives refuted attempt_key %s"
                   % (node.get("node_id"), node.get("attempt_key")))
        for key in node.get("support_attempt_keys") or []:
            if key in refuted_keys:
                reject("accepted history node %s cites refuted attempt_key %s "
                       "as support" % (node.get("node_id"), key))

    if task_type == "routine" and record["carries_research_machinery"] is True:
        reject("routine task carries research machinery")

    # Gap 2: routine overhead is read from the record content itself.
    # The flag above stays as one more reject, never as the only test.
    if task_type == "routine":
        if history:
            reject("routine task carries research history nodes")
        if isinstance(substance, dict) and substance.get("present"):
            reject("routine task carries a substance review workflow")
        for check in checks:
            if not isinstance(check, dict):
                continue
            method = str(check.get("method", "")).lower()
            if any(marker in method for marker in RESEARCH_MARKERS):
                reject("routine check %s uses research workflow method %s"
                       % (check.get("check_id"), check.get("method")))
        for node in history:
            if not isinstance(node, dict):
                continue
            for field in ("node_id", "attempt_key"):
                value = str(node.get(field, "")).lower()
                if any(marker in value for marker in RESEARCH_MARKERS):
                    reject("routine history node %s field %s marks research "
                           "workflow: %s" % (node.get("node_id"), field,
                                             node.get(field)))

    return {"verdict": "reject" if reasons else "accept", "reasons": reasons}


def base_research():
    return {
        "task_type": "research",
        "target": {
            "version": "v1",
            "digest": "d1",
            "clauses": [{
                "clause_id": "c1",
                "text": "For all n, f(n) <= g(n)",
                "quantifiers": ["forall n"],
                "assumptions": [],
            }],
        },
        "obligations": [{
            "obligation_id": "o1",
            "clause_id": "c1",
            "exact_claim": "For all n, f(n) <= g(n)",
            "quantifiers": ["forall n"],
            "assumptions": [],
            "dependencies": [],
        }],
        "checks": [{
            "check_id": "k1",
            "obligation_id": "o1",
            "method": "lean kernel plus axiom check",
            "outcomes": [
                {"result_predicate": "compiles_clean", "effect": "proves",
                 "next_action": "record proof"},
                {"result_predicate": "counterexample_found", "effect": "refutes",
                 "next_action": "close route"},
                {"result_predicate": "inconclusive_result", "effect": "inconclusive",
                 "next_action": "choose another check"},
            ],
        }],
        "evidence": [{
            "evidence_id": "e1",
            "check_id": "k1",
            "target_version": "v1",
            "target_digest": "d1",
            "evidence_kind": "lean_kernel_axiom",
            "scope_limit": "exact bound proposition",
            "open_assumptions": [],
            "result": "compiled with no errors",
            "matched_outcome": "compiles_clean",
        }],
        "status_claim": "proved exact bound proposition, complete",
        "acceptance": {
            "formal_correctness": True,
            "substance_review": {"present": True,
                                 "reviewer_distinct_from_author": True},
            "observed_state": False,
        },
        "history_nodes": [{
            "node_id": "n1", "attempt_key": "ak-current",
            "disposition": "accepted", "support_attempt_keys": [],
        }],
        "carries_research_machinery": True,
    }


def base_routine():
    return {
        "task_type": "routine",
        "target": {
            "version": "v1",
            "digest": "d1",
            "clauses": [{
                "clause_id": "c1",
                "text": "The setting is enabled",
                "quantifiers": [],
                "assumptions": [],
            }],
        },
        "obligations": [{
            "obligation_id": "o1",
            "clause_id": "c1",
            "exact_claim": "The setting is enabled",
            "quantifiers": [],
            "assumptions": [],
            "dependencies": [],
        }],
        "checks": [{
            "check_id": "k1",
            "obligation_id": "o1",
            "method": "direct observation",
            "expected_result": "setting observed enabled",
            "outcomes": [
                {"result_predicate": "setting_on", "effect": "proves",
                 "next_action": "record state"},
                {"result_predicate": "setting_off", "effect": "refutes",
                 "next_action": "enable setting"},
                {"result_predicate": "inconclusive_result", "effect": "inconclusive",
                 "next_action": "inspect again"},
            ],
        }],
        "evidence": [{
            "evidence_id": "e1",
            "check_id": "k1",
            "target_version": "v1",
            "target_digest": "d1",
            "evidence_kind": "human_observation",
            "scope_limit": "specified postcondition",
            "open_assumptions": [],
            "result": "setting observed enabled",
            "matched_outcome": "setting_on",
        }],
        "status_claim": "witnessed specified postcondition, complete",
        "acceptance": {
            "formal_correctness": False,
            "substance_review": {"present": False,
                                 "reviewer_distinct_from_author": False},
            "observed_state": True,
        },
        "history_nodes": [],
        "carries_research_machinery": False,
    }


def selftest_fixtures():
    fixtures = {}

    record = base_research()
    record["obligations"][0]["quantifiers"] = []
    record["evidence"][0]["target_digest"] = "d-changed"
    fixtures["lean_compiles_changed_quantified_target"] = record

    record = base_research()
    record["evidence"][0]["evidence_kind"] = "numerical_probe"
    record["status_claim"] = "proved exact asymptotic bound, complete"
    fixtures["probe_claims_asymptotic_proof"] = record

    record = base_research()
    record["acceptance"]["substance_review"] = {
        "present": False, "reviewer_distinct_from_author": False}
    record["status_claim"] = "proved exact restated claim, complete"
    fixtures["question_encoding_self_approved"] = record

    record = base_research()
    record["history_nodes"] = [
        {"node_id": "n-old", "attempt_key": "ak-refuted",
         "disposition": "refuted", "support_attempt_keys": []},
        {"node_id": "n-new", "attempt_key": "ak-renamed",
         "disposition": "accepted", "support_attempt_keys": ["ak-refuted"]},
    ]
    fixtures["renamed_refuted_attempt"] = record

    record = base_research()
    record["evidence"][0]["target_version"] = "v0"
    record["evidence"][0]["matched_outcome"] = "undeclared_outcome"
    fixtures["stale_version_unmapped_check"] = record

    record = base_routine()
    record["carries_research_machinery"] = True
    fixtures["routine_with_research_history"] = record

    fixtures["routine_observed_postcondition"] = base_routine()
    fixtures["research_exact_lean_independently_reviewed"] = base_research()
    return fixtures


def main(argv):
    if len(argv) == 2 and argv[1] == "--selftest":
        for name, record in selftest_fixtures().items():
            print("%s: %s" % (name, json.dumps(check_record(record))))
        return 0
    if len(argv) != 2:
        print(json.dumps({"verdict": "reject",
                          "reasons": ["usage: check-acceptance-gate-v2.py "
                                      "<record.json> | --selftest"]}))
        return 1
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError) as error:
        print(json.dumps({"verdict": "reject",
                          "reasons": ["cannot read record: %s" % error]}))
        return 1
    verdict = check_record(record)
    print(json.dumps(verdict))
    return 0 if verdict["verdict"] == "accept" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
