#!/usr/bin/env python3
import json, subprocess, tempfile, sys, pathlib, hashlib

checker = pathlib.Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else pathlib.Path(__file__).with_name("progress_guard.py")
)


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def case(
    name,
    wanted,
    initial="lower 3",
    kind="bound",
    after="lower 4",
    deps=None,
    reviewer="Eve",
    prior=False,
    reopen=None,
    route="path",
    burden="aux",
    preflight=False,
):
    with tempfile.TemporaryDirectory() as d:
        led = pathlib.Path(d) / "h"
        f = pathlib.Path(d) / "f"

        def run(action, data=None, *args):
            if data is not None:
                f.write_text(json.dumps(data))
                args = [f]
            return subprocess.run(
                [sys.executable, checker, action, led, *args],
                capture_output=True,
                text=True,
            )

        def ok(p):
            assert p.returncode == 0, p.stderr
            return json.loads(p.stdout)

        head = ok(
            run(
                "init",
                dict(target="theorem", scope="all admissible points", initial=initial),
            )
        )["head"]
        c = dict(
            parent=head,
            author="Alice",
            route="path",
            burden="aux",
            before=initial,
            after=initial,
            kind="unchanged",
            evidence="old note",
            substitution="identity",
            dependencies={},
            reopen=None,
        )
        if prior:
            r = None
            if prior == "lemma":
                c.update(kind="lemma", dependencies={"result": "source:proof 2"})
                r = dict(
                    claim=digest(c), reviewer="Bob", challenge="check", finding="lemma"
                )
            head = ok(run("append", dict(claim=c, review=r)))["head"]
        before = led.read_bytes()
        if preflight:
            p = run("preflight", None, route, burden)
        else:
            c.update(
                parent=head,
                route=route,
                burden=burden,
                kind=kind,
                evidence="new note",
                after=after,
                dependencies=deps
                if deps is not None
                else {"result": ["lemma"], "lemma": "source:proof 2"},
                reopen=reopen,
            )
            review = dict(
                claim=digest(c),
                reviewer=reviewer,
                challenge="Check every case",
                finding=kind,
            )
            p = run("append", dict(claim=c, review=review))
        success = p.returncode == 0
        if not success:
            assert before == led.read_bytes()
        if success and not preflight:
            assert ok(run("status"))["baseline"] == after
        if success != wanted or "Traceback" in p.stderr or (not success and p.stdout):
            raise AssertionError((name, p.stdout, p.stderr))
        print("PASS", name)


case("valid bound", True)
case("tie", False, after="lower 6/2")
case("regression", False, after="lower 2")
case("cycle", False, deps={"result": ["result"]})
case("leaf cycle", False, deps={"result": "source:result"})
case("indirect leaf cycle", False, deps={"result": ["a"], "a": "source:result"})
case("target", False, deps={"result": "source:theorem"})
case("self-review", False, reviewer=" ALICE ")
case("self-review invisible", False, reviewer="Ali\u200bce")
case("retired burden", False, prior=True, route="new")
case("retired preflight", False, prior=True, route="new", preflight=True)
case(
    "retired invisible",
    False,
    prior=True,
    route="path\u200b",
    burden="aux\u200b",
    preflight=True,
)
case(
    "reopen with baseline",
    False,
    prior=True,
    reopen={"reason": "independent-input", "source": "source:lower 3"},
    deps={"result": "source:lower 3"},
)
case("upper case regression", False, initial="Upper 3", after="Upper 4", kind="target")
case("restatement", False, initial="x > 0", after="0 < x", kind="target")
case("mere punctuation", False, initial="open", after="open.", kind="target")
case("positive target", True, initial="open", kind="target", after="proved")
case("self as independent source", False, deps={"result": "source:new note"})
case("self review variation selector", False, reviewer="Alice\ufe0f")
case(
    "retired invisible variation selector",
    False,
    prior=True,
    route="path\ufe0f",
    burden="aux\ufe0f",
    preflight=True,
)
case("malformed", False, deps={"result": None})
case(
    "reopen with used input spacing",
    False,
    prior="lemma",
    reopen={"reason": "independent-input", "source": "source: proof 2"},
    deps={"result": "source: proof 2"},
)
case(
    "reopen with legitimate input",
    True,
    prior="lemma",
    reopen={"reason": "independent-input", "source": "source:proof 3"},
    deps={"result": "source:proof 3"},
)
case(
    "reopen with used input",
    False,
    prior="lemma",
    reopen={"reason": "independent-input", "source": "source:proof 2"},
    deps={"result": "source:proof 2"},
)
