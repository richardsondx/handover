"""Shared progress ledger. Python 3.9+. No proof or launch authority."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unicodedata
from fractions import Fraction


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def key(value):
    require(isinstance(value, str) and value.strip(), "missing text")
    value = unicodedata.normalize("NFKC", value).casefold()
    require(
        not any(
            unicodedata.category(ch) in ("Cf", "Cs")
            or "VARIATION SELECTOR" in unicodedata.name(ch, "")
            for ch in value
        ),
        "invisible text",
    )
    return " ".join(value.split())


def source_id(value):
    require(isinstance(value, str) and value.startswith("source:"), "missing source")
    return key(value[7:])


def exact(obj, fields):
    require(
        isinstance(obj, dict) and set(obj) == set(fields.split()), "expected " + fields
    )


def verify(rows):
    require(isinstance(rows, list) and rows, "empty history")
    base = rows[0]
    exact(base, "target scope initial")
    for value in base.values():
        key(value)
    current = base["initial"]
    head = digest(base)
    retired, seen, inputs, decisions = set(), set(), set(), []
    for entry in rows[1:]:
        exact(entry, "claim review")
        c, review = entry["claim"], entry["review"]
        exact(
            c,
            "parent author route burden before after kind evidence substitution dependencies reopen",
        )
        for field in (
            "author",
            "route",
            "burden",
            "before",
            "after",
            "evidence",
            "substitution",
        ):
            key(c[field])
        require(
            c["parent"] == head and c["before"] == current, "stale head or baseline"
        )
        kind = c["kind"]
        require(
            kind
            in ("unchanged", "refutation", "lemma", "reduction", "bound", "target"),
            "unknown result",
        )
        deps = c["dependencies"]
        require(isinstance(deps, dict), "dependency map required")
        graph = {key(name): edges for name, edges in deps.items()}
        require(len(graph) == len(deps), "duplicate premise")
        done, active = set(), set()

        def visit(node):
            require(
                node in graph and node not in active and node != key(base["target"]),
                "unknown, cyclic or target-dependent premise",
            )
            if node in done:
                return
            active.add(node)
            edges = graph[node]
            if isinstance(edges, list):
                require(edges, "empty derivation")
                for edge in edges:
                    visit(key(edge))
            else:
                require(
                    source_id(edges)
                    not in set(graph)
                    | {
                        key(base["target"]),
                        key(current),
                        key(base["initial"]),
                        key(c["after"]),
                        key(c["evidence"]),
                    },
                    "missing independent source",
                )
            active.remove(node)
            done.add(node)

        if kind != "unchanged" or c["reopen"] is not None:
            visit("result")
            require(done == set(graph), "disconnected premises")
            exact(review, "claim reviewer challenge finding")
            require(review["claim"] == digest(c), "review of a different claim")
            require(key(review["reviewer"]) != key(c["author"]), "self review")
            key(review["challenge"])
            require(review["finding"] == kind, "review disagreement")
        else:
            require(
                review is None and not deps,
                "use null review and empty dependencies for stops",
            )

        route, burden = key(c["route"]), key(c["burden"])
        evidence = key(c["evidence"])
        require(
            evidence not in seen and evidence not in inputs, "evidence already recorded"
        )
        seen.add(evidence)
        blocked = route in retired or burden in retired
        fresh = c["reopen"]
        if blocked:
            exact(fresh, "reason source")
            require(
                fresh["reason"] in ("independent-input", "correction"),
                "reopening reason",
            )
            source = source_id(fresh["source"])
            require(
                source not in inputs
                and source not in seen
                and any(
                    isinstance(v, str) and source_id(v) == source for v in deps.values()
                ),
                "reopening requires unused cited input",
            )
        else:
            require(fresh is None, "unexpected reopening")
        inputs.update(source_id(v) for v in deps.values() if isinstance(v, str))
        changed = kind in ("bound", "target")
        require(changed == (key(current) != key(c["after"])), "wrong target credit")
        if not changed:
            require(c["after"] == current, "preserve the exact baseline")
        if kind == "target":
            require(
                current == "open" and c["after"] in ("proved", "disproved"),
                "symbolic target requires open to proved or disproved",
            )
        if kind == "bound":
            direction, old = current.split()
            sense, new = c["after"].split()
            require(
                sense == direction and direction in ("upper", "lower"),
                "bound direction",
            )
            gain = Fraction(old) - Fraction(new)
            require(gain > 0 if direction == "upper" else gain < 0, "no strict gain")
        current = c["after"]
        retired.update((route, burden))
        head = digest(entry)
        decisions.append({"kind": kind, "targetChanged": changed, "route": route})
    return dict(
        head=head,
        baseline=current,
        target=base["target"],
        scope=base["scope"],
        retired=sorted(retired),
        decisions=decisions,
    )


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON key")
    return dict(pairs)


def read(path):
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["init", "status", "append", "digest", "preflight"]
    )
    parser.add_argument("file", type=Path)
    parser.add_argument("args", nargs="*")
    opt = parser.parse_args()
    action, path, args = opt.action, opt.file, opt.args
    require(
        len(args) == dict(init=1, append=1, status=0, digest=0, preflight=2)[action],
        "wrong argument count",
    )
    if action == "digest":
        print(digest(read(path)))
        return
    if action in ("status", "preflight"):
        report = verify(read(path))
        print(json.dumps(report, ensure_ascii=False))
        if action == "preflight":
            require(
                not set(map(key, args)).intersection(report["retired"]),
                "STOP retired route or burden. Review new input before reopening",
            )
        return
    lock = path.with_name(path.name + ".lock")
    with lock.open("x"):
        try:
            if action == "init":
                require(not path.exists(), "history already exists")
                rows = []
            else:
                rows = read(path)
                verify(rows)
            rows.append(read(Path(args[0])))
            report = verify(rows)
            with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as out:
                json.dump(rows, out, indent=2, allow_nan=False)
                out.write("\n")
            os.replace(out.name, path)
            print(json.dumps(report))
        finally:
            lock.unlink()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, ZeroDivisionError, RecursionError) as exc:
        sys.exit("STOP " + str(exc))
