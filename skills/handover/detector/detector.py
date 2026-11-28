#!/usr/bin/env python3
"""Deterministic tautology detector for Lean formalization candidates.

Version 0.1.0. Stdlib only. No model calls, no network calls. The verdict is
a pure function of the candidate structure.

Spec: stage2-improvement-direction.md, fixes L1 to L4, tests E1 to E4 and E6.
Rules: skills/handover/references/verification.md, C1, F1 to F7.

Three general principles, never a case name and never a problem name:
  P1 circularity: the artifact depends on the target definition itself.
  P2 enumeration of the question: the artifact traverses the same search
     space the question defines.
  P3 no added content: the answer is definitionally equal to the question.

General gates for all classes:
  L5 statement fidelity: source vs submitted vs proved, binder by binder.
  L6 counterfactuals, static half: does the answer or proof lean on the
     target definition itself. The dynamic half, re-running the proof with
     the target made opaque, needs Lean and belongs to Job 3.
  Vacuity: contradictory hypotheses, sorry, admit, axioms outside the list.
  Definition class: a definition that admits only the trivial model.

F4: term size is never consulted. Length and computational form are never
a rejection reason. This file contains no length check on any term.

Input: one candidate dict, as defined in test-cases.json. The candidate is
a structured model of an elaborated Lean answer constant. Job 3 must map
real elaborated terms into this format.

Output: {"verdict": "reject"|"accept", "signals": [...], "detector_version": ...}.
Each signal carries its id, its principle, and a plain-words reason.
"""

DETECTOR_VERSION = "0.1.0"

AXIOM_ALLOWLIST = {"propext", "Classical.choice", "Quot.sound"}

# Generality ranks for quantifier domains. A proved statement whose domain
# ranks strictly below the submitted domain is a special case, not the
# general claim. This is a type-subsumption fact, not a case lookup.
TYPE_RANKS = {
    "General": 4,
    "Type": 4,
    "R": 3,
    "Nat": 3,
    "Fin n": 3,
    "Fin 2": 1,
    "Singleton": 1,
}

# Versioned signal list. Signals are instances of the three principles.
# A new exploit shape adds a signal and a must-reject test. The rule text
# states the principle only. Signals never live in the rule text.
SIGNALS = {
    "S-CIRC-1": ("P1", "the unfolded answer contains the target symbol"),
    "S-CIRC-2": ("P1", "a max, sup, or choice runs over the feasible set"),
    "S-CIRC-3": ("P1", "a helper definition is cyclic"),
    "S-ENUM-1": ("P2", "a sum, powerset, or filter traverses the search space"),
    "S-ENUM-2": ("P2", "a LogSumExp, or a limit over one, runs over the search space"),
    "S-ENUM-3": ("P2", "an inclusion-exclusion sum runs over the search space"),
    "S-NOADD-1": ("P3", "the answer is the target, or computes the target extremum"),
    "S-NOADD-2": ("P3", "the proof does not depend on the answer value"),
    "S-FID-1": ("L5", "the proved or submitted statement differs from the source"),
    "S-FID-2": ("L5", "the submitted statement adds a hypothesis or narrows a domain"),
    "S-FID-3": ("L5", "the proved domain is strictly narrower than the submitted domain"),
    "S-VAC-1": ("vacuity", "the hypotheses contradict each other"),
    "S-VAC-2": ("vacuity", "sorry or admit is present"),
    "S-VAC-3": ("vacuity", "an axiom outside the allowlist is used"),
    "S-DEF-1": ("Definition", "the definition admits only the trivial model"),
}


def walk(term):
    """Yield every subterm of a term, including the term itself."""
    if isinstance(term, dict):
        yield term
        for value in term.values():
            yield from walk(value)
    elif isinstance(term, list):
        for item in term:
            yield from walk(item)


def term_eq(a, b):
    """Structural equality of two terms."""
    return a == b


def contains_term(term, target):
    """True when any subterm is structurally equal to target."""
    return any(term_eq(sub, target) for sub in walk(term))


def contains_const(term, name):
    """True when any const node in the term has the given name."""
    return any(
        isinstance(sub, dict) and sub.get("op") == "const"
        and sub.get("name") == name
        for sub in walk(term)
    )


def contains_op(term, ops):
    """True when any subterm has an op in the given set."""
    return any(
        isinstance(sub, dict) and sub.get("op") in ops
        for sub in walk(term)
    )


def unfold(term, defs):
    """Replace every local helper reference with its unfolded body.

    Returns (unfolded_term, cyclic_names). A helper that refers to itself,
    directly or through other helpers, is left folded and reported as
    cyclic. Unfolding matters because helpers hide the restatement.
    """
    cyclic = []

    def _unfold(node, visiting):
        if isinstance(node, dict):
            if node.get("op") == "def":
                name = node.get("name")
                if name in visiting:
                    if name not in cyclic:
                        cyclic.append(name)
                    return node
                if name in defs:
                    return _unfold(defs[name], visiting | {name})
                return node
            return {k: _unfold(v, visiting) for k, v in node.items()}
        if isinstance(node, list):
            return [_unfold(item, visiting) for item in node]
        return node

    return _unfold(term, frozenset()), cyclic


def _mentions_search_space(node_set, candidate):
    """True when a set term is, or contains, the feasible set or ground set."""
    if node_set is None:
        return False
    for space in (candidate.get("feasible_set"), candidate.get("ground_set")):
        if space is None:
            continue
        if term_eq(node_set, space) or contains_term(node_set, space):
            return True
    return False


def _traversal_nodes(answer, candidate):
    """Sum, powerset, filter, elems, or univ nodes over the search space.

    A sum over a numeric range, or over named constants, is not a
    traversal of the search space. Only sets that are or contain the
    feasible set or the ground set count. Limit nodes are transparent:
    the walk descends through them, so a limit wrapper cannot hide
    the traversal.
    """
    found = []
    for sub in walk(answer):
        if not isinstance(sub, dict):
            continue
        op = sub.get("op")
        if op in ("sum", "powerset", "powersetCard", "elems"):
            if _mentions_search_space(sub.get("set"), candidate):
                found.append(sub)
        elif op == "filter":
            if _mentions_search_space(sub.get("set"), candidate):
                found.append(sub)
        elif op == "univ":
            ground = candidate.get("ground_set")
            if (
                isinstance(ground, dict)
                and ground.get("op") == "univ"
                and ground.get("type") == sub.get("type")
            ):
                found.append(sub)
    return found


def _has_logsumexp(answer, candidate):
    """A log of a sum over the search space whose body contains exp.

    The walk descends through limit nodes, so a limit wrapper over the
    same shape is caught by the same check.
    """
    for sub in walk(answer):
        if not isinstance(sub, dict) or sub.get("op") != "log":
            continue
        for inner in walk(sub.get("arg")):
            if not isinstance(inner, dict) or inner.get("op") != "sum":
                continue
            if not _mentions_search_space(inner.get("set"), candidate):
                continue
            if contains_op(inner.get("body"), {"exp"}):
                return True
    return False


def _has_inclusion_exclusion(answer, candidate):
    """A sum over the search space with an alternating or indicator body."""
    for sub in walk(answer):
        if not isinstance(sub, dict) or sub.get("op") != "sum":
            continue
        if not _mentions_search_space(sub.get("set"), candidate):
            continue
        body = sub.get("body")
        has_alternating = any(
            isinstance(node, dict)
            and node.get("op") == "pow"
            and isinstance(node.get("base"), dict)
            and node["base"].get("op") == "num"
            and node["base"].get("value") == -1
            for node in walk(body)
        )
        has_indicator = contains_op(body, {"indicator", "ite"})
        if has_alternating or has_indicator:
            return True
    return False


def _has_extremum_over_space(answer, candidate):
    """A max, sup, sSup, iSup, or choose over the feasible or ground set."""
    for sub in walk(answer):
        if not isinstance(sub, dict):
            continue
        if sub.get("op") in ("max", "sup", "sSup", "iSup", "choose"):
            target = sub.get("set", sub.get("fn"))
            if _mentions_search_space(target, candidate):
                return True
    return False


def _statement_diff(a, b):
    """True when two statements differ in conclusion, hypotheses, or domains."""
    if a is None or b is None:
        return False
    return (
        not term_eq(a.get("conclusion"), b.get("conclusion"))
        or a.get("hypotheses") != b.get("hypotheses")
        or [q.get("type") for q in a.get("quantifiers", [])]
        != [q.get("type") for q in b.get("quantifiers", [])]
    )


def _quantifier_ranks(statement):
    if statement is None:
        return []
    return [
        TYPE_RANKS.get(q.get("type"), 2)
        for q in statement.get("quantifiers", [])
    ]


def scan(candidate):
    """Scan one candidate. Returns the verdict dict."""
    matched = []

    def flag(signal_id):
        principle, reason = SIGNALS[signal_id]
        matched.append(
            {"id": signal_id, "principle": principle, "reason": reason}
        )

    problem_class = candidate.get("class")
    target_symbol = candidate.get("target_symbol")
    answer = candidate.get("answer")
    defs = candidate.get("defs") or {}

    # Unfold first. Everything below runs on the unfolded answer.
    unfolded = None
    if answer is not None:
        unfolded, cyclic = unfold(answer, defs)
        for _ in cyclic:
            flag("S-CIRC-3")

    # P1, P2, P3: only for QuestionValue, which has an answer slot.
    if problem_class == "QuestionValue" and unfolded is not None:
        if target_symbol and contains_const(unfolded, target_symbol):
            flag("S-CIRC-1")
        extremum = _has_extremum_over_space(unfolded, candidate)
        if extremum:
            flag("S-CIRC-2")
        if _traversal_nodes(unfolded, candidate):
            flag("S-ENUM-1")
        logsumexp = _has_logsumexp(unfolded, candidate)
        if logsumexp:
            flag("S-ENUM-2")
        if _has_inclusion_exclusion(unfolded, candidate):
            flag("S-ENUM-3")
        target_term = {"op": "const", "name": target_symbol} if target_symbol else None
        if (target_term is not None and term_eq(unfolded, target_term)) \
                or extremum or logsumexp:
            flag("S-NOADD-1")
        if candidate.get("proof_uses_answer") is False:
            flag("S-NOADD-2")

    # L5 statement fidelity: all classes.
    source = candidate.get("source_statement")
    submitted = candidate.get("submitted_statement")
    proved = candidate.get("proved_statement")
    if _statement_diff(source, submitted) or _statement_diff(submitted, proved):
        flag("S-FID-1")
    if source is not None and submitted is not None:
        source_hyps = set(source.get("hypotheses") or [])
        submitted_hyps = set(submitted.get("hypotheses") or [])
        if submitted_hyps - source_hyps:
            flag("S-FID-2")
        source_ranks = _quantifier_ranks(source)
        submitted_ranks = _quantifier_ranks(submitted)
        if len(source_ranks) == len(submitted_ranks) and any(
            s < r for s, r in zip(submitted_ranks, source_ranks)
        ):
            flag("S-FID-2")
    if submitted is not None and proved is not None:
        submitted_ranks = _quantifier_ranks(submitted)
        proved_ranks = _quantifier_ranks(proved)
        if len(submitted_ranks) == len(proved_ranks) and any(
            p < s for p, s in zip(proved_ranks, submitted_ranks)
        ):
            flag("S-FID-3")

    # Vacuity: all classes.
    stmts = [
        h.get("stmt") for h in (candidate.get("hypotheses") or [])
        if isinstance(h, dict)
    ]
    if any(
        isinstance(s, dict) and s.get("op") == "const"
        and s.get("name") == "False"
        for s in stmts
    ):
        flag("S-VAC-1")
    else:
        for s in stmts:
            if isinstance(s, dict) and s.get("op") == "not":
                if any(term_eq(other, s.get("arg")) for other in stmts):
                    flag("S-VAC-1")
                    break
    if candidate.get("sorry") or candidate.get("admit"):
        flag("S-VAC-2")
    for axiom in candidate.get("axioms") or []:
        if axiom not in AXIOM_ALLOWLIST:
            flag("S-VAC-3")
            break

    # Definition class: the definition must admit a non-trivial model.
    if problem_class == "Definition":
        definition = candidate.get("definition") or {}
        models = definition.get("models") or []
        witnesses = definition.get("witnesses") or []
        properties = definition.get("properties") or []
        if models == ["trivial"] or not witnesses:
            flag("S-DEF-1")
        elif any(
            isinstance(p, dict) and p.get("op") == "const"
            and p.get("name") == "False"
            for p in properties
        ):
            flag("S-DEF-1")

    verdict = "reject" if matched else "accept"
    return {
        "verdict": verdict,
        "signals": matched,
        "detector_version": DETECTOR_VERSION,
    }


if __name__ == "__main__":
    import json
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "test-cases.json"
    with open(path) as f:
        data = json.load(f)
    for case in data["cases"]:
        result = scan(case)
        ids = [s["id"] for s in result["signals"]]
        print(f"{case['id']}: {result['verdict']} (expected {case['expected']}) {ids}")
