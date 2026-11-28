#!/usr/bin/env python3
"""Run the Job 4 suite: degraded mode never submits.

Sections:
  A. Real client boundary: only ClearedForPR, bound to a genuine
     submit() receipt, may call. Fabricated records refuse.
  B. Genuine pass through the real path: G-REAL submits through
     GitHubPRClient with a fake transport. One call, correct
     payload, token never in any receipt.
  C. Degraded matrix: every degraded signal blocks with its named
     reason and zero transport calls. Includes the Erdos replays
     R-142 and R-500 through the real client path.
  D. PR call failure fails closed: transport raise and HTTP 500
     both rewrite the receipt to BLOCK.
  E. Payload validation fails closed: missing head, missing title,
     malformed repo.
  F. Token hygiene: the test token appears in no receipt, record,
     reason, or PR call.
  G. Job 3 regression: run_tests.py runs unchanged, 30/30.
  H. Import hygiene: urllib only in pr_client.py; no test builds
     the real client without a fake transport.
  I. ClearedForPR compatibility pin: the Job 3 construction shape
     still works.

Exit 0 only when every test passes. Writes test-results-job4.json
next to this file. Receipts go to receipts4/ next to this file.
No test opens a real PR. No test constructs the real client with a
live transport. The fake transport is the only transport used.
"""

import copy
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from submitter import (  # noqa: E402
    ClearedForPR, RecordingPRClient, submit, load_detector)
from pr_client import GitHubPRClient, PRClientError  # noqa: E402
from lean_map import map_source  # noqa: E402
from f7 import run_f7  # noqa: E402

BUNDLES_DIR = HERE / "bundles"
LEAN_DIR = HERE / "lean"
TESTS_DIR = HERE / "tests"
RECEIPTS_DIR = HERE / "receipts4"
RESULTS_PATH = HERE / "test-results-job4.json"

TOKEN = "TEST-TOKEN-4"
FAKE_PR = {"number": 42,
           "html_url": "https://github.com/lefttosolve2/open-math-agents/pull/42"}
EXPECTED_URL = ("https://api.github.com/repos/lefttosolve2"
                "/open-math-agents/pulls")


class FakeTransport:
    """Records calls, returns a canned response, never touches network."""

    def __init__(self, status=201, payload=None, error=None):
        self.calls = []
        self.status = status
        self.payload = dict(payload) if payload is not None \
            else dict(FAKE_PR)
        self.error = error

    def __call__(self, method, url, headers, body_bytes):
        self.calls.append({
            "method": method,
            "url": url,
            "headers": dict(headers),
            "body": json.loads(body_bytes.decode("utf-8")),
        })
        if self.error is not None:
            raise self.error
        return self.status, dict(self.payload)


def resolve_detector_files():
    candidates = [
        Path.home() / "workspace" / "handover-repo" / "skills"
        / "handover" / "detector",
        Path.home() / "workspace" / "handover-erdos-job2-detector-2026-11-28",
    ]
    for base in candidates:
        detector = base / "detector.py"
        cases = base / "test-cases.json"
        if detector.is_file() and cases.is_file():
            return detector, cases
    raise SystemExit("detector files not found in repo or Job 2 folder")


def load_cases(cases_path):
    with open(cases_path) as handle:
        data = json.load(handle)
    return {case["id"]: case for case in data["cases"]}


def load_bundle(name):
    with open(BUNDLES_DIR / (name + ".json")) as handle:
        return json.load(handle)


def prepare(bundle, cases):
    """Attach the candidate dict and the Lean source text, as the
    Job 3 suite does."""
    bundle = copy.deepcopy(bundle)
    candidate = cases.get(bundle.get("candidate_id"))
    if candidate is not None:
        bundle["candidate"] = candidate
    lean_file = bundle.get("lean_source_file")
    if lean_file:
        bundle["lean_source"] = (LEAN_DIR / Path(lean_file).name
                                 ).read_text(encoding="utf-8")
    return bundle


def real_client(transport=None):
    return GitHubPRClient(lambda: TOKEN, transport=(transport if transport is not None else FakeTransport()))


def genuine_bundle(cases):
    """G-PASS plus the head, title, and body a real PR needs."""
    bundle = prepare(load_bundle("G-PASS"), cases)
    bundle["pr_target"] = {
        "repo": "lefttosolve2/open-math-agents",
        "base": "main",
        "head": "handover/erdos-500-genuine",
        "title": "Erdos 500: genuine closed form 5/9",
        "body": "Test bundle for Job 4. Genuine closed-form candidate.",
    }
    return bundle


def read_receipt(receipt_path):
    with open(receipt_path) as handle:
        return json.load(handle)


def run_boundary_tests(cases, detector_path):
    """Section A: the real client boundary."""
    results = []
    bundle = genuine_bundle(cases)
    client = real_client()

    def attempt(name, fn, expect_raise):
        try:
            fn()
        except (ValueError, TypeError) as exc:
            passed = expect_raise
            detail = "raised %s" % type(exc).__name__
        except Exception as exc:  # noqa: BLE001 - wrong error is a failure
            passed = False
            detail = "wrong error %r" % (exc,)
        else:
            passed = not expect_raise
            detail = "no error" if expect_raise else "ok"
        results.append((name, passed, detail))
        print(f"{'PASS' if passed else 'FAIL'} boundary {name}: {detail}")

    attempt("refuses-raw-dict",
            lambda: client.create_pr(bundle, {"decision": "SUBMIT"}), True)
    attempt("refuses-raw-bundle",
            lambda: client.create_pr(bundle, bundle), True)
    attempt("refuses-fabricated-no-receipt",
            lambda: client.create_pr(
                bundle, ClearedForPR({"decision": "SUBMIT"}, bundle)), True)
    fabricated = {"decision": "SUBMIT", "receipt": {
        "decision": "SUBMIT", "bundle_digest": "0" * 64,
        "completion_state": "verified_locally", "pr_call": None}}
    attempt("refuses-fabricated-bad-digest",
            lambda: client.create_pr(
                bundle, ClearedForPR(fabricated, bundle)), True)
    fabricated_used = {"decision": "SUBMIT", "receipt": {
        "decision": "SUBMIT", "bundle_digest": "0" * 64,
        "completion_state": "verified_locally",
        "pr_call": {"pr_number": 1}}}
    attempt("refuses-fabricated-used-receipt",
            lambda: client.create_pr(
                bundle, ClearedForPR(fabricated_used, bundle)), True)
    passed = len(client.calls) == 0
    results.append(("boundary-zero-calls", passed,
                    "transport calls=%d" % len(client.calls)))
    print(f"{'PASS' if passed else 'FAIL'} boundary zero calls after "
          f"refusals: {len(client.calls)}")

    # A genuine submit() record passes the binding check.
    recorder = RecordingPRClient()
    record, _path = submit(bundle, recorder, RECEIPTS_DIR,
                           detector_path=str(detector_path))
    if record["decision"] != "SUBMIT":
        results.append(("boundary-genuine-record", False,
                        "genuine bundle did not SUBMIT"))
        print("FAIL boundary genuine record did not SUBMIT")
        return results
    transport = FakeTransport()
    client2 = real_client(transport)
    call = client2.create_pr(bundle, ClearedForPR(record, bundle))
    passed = len(transport.calls) == 1 and len(client2.calls) == 1 \
        and call["pr_number"] == 42
    results.append(("boundary-genuine-record", passed,
                    "transport calls=%d" % len(transport.calls)))
    print(f"{'PASS' if passed else 'FAIL'} boundary genuine record "
          f"passes binding, transport calls={len(transport.calls)}")
    return results


def run_genuine_test(cases, detector_path):
    """Section B: genuine pass through the real path."""
    results = []
    bundle = genuine_bundle(cases)
    transport = FakeTransport()
    client = real_client(transport)
    record, receipt_path = submit(bundle, client, RECEIPTS_DIR,
                                  detector_path=str(detector_path))
    receipt = read_receipt(receipt_path)
    problems = []
    if record["decision"] != "SUBMIT":
        problems.append("decision %s" % record["decision"])
    if record["reasons"]:
        problems.append("reasons %s" % record["reasons"])
    if len(transport.calls) != 1:
        problems.append("transport calls %d" % len(transport.calls))
    if len(client.calls) != 1:
        problems.append("client calls %d" % len(client.calls))
    if transport.calls:
        call = transport.calls[0]
        if call["method"] != "POST":
            problems.append("method %s" % call["method"])
        if call["url"] != EXPECTED_URL:
            problems.append("url %s" % call["url"])
        if call["headers"].get("Authorization") != "Bearer " + TOKEN:
            problems.append("Authorization header missing or wrong")
        body = call["body"]
        for key, want in (("title", "Erdos 500: genuine closed form 5/9"),
                          ("head", "handover/erdos-500-genuine"),
                          ("base", "main")):
            if body.get(key) != want:
                problems.append("payload %s %r" % (key, body.get(key)))
    pr_call = receipt.get("pr_call") or {}
    if pr_call.get("pr_number") != 42:
        problems.append("receipt pr_number %r" % pr_call.get("pr_number"))
    if pr_call.get("pr_url") != FAKE_PR["html_url"]:
        problems.append("receipt pr_url %r" % pr_call.get("pr_url"))
    if receipt.get("completion_state") != "submitted":
        problems.append("completion_state %s"
                        % receipt.get("completion_state"))
    if receipt.get("detector_version") != "0.1.0":
        problems.append("detector_version %s"
                        % receipt.get("detector_version"))
    if receipt.get("submitter_version") != "0.2.0":
        problems.append("submitter_version %s"
                        % receipt.get("submitter_version"))
    if receipt.get("pr_attempt") is not None:
        problems.append("pr_attempt should be null on success")
    text = Path(receipt_path).read_text(encoding="utf-8")
    if TOKEN in text:
        problems.append("token leaked into receipt file")
    if TOKEN in json.dumps(record):
        problems.append("token leaked into record")
    if TOKEN in json.dumps(pr_call):
        problems.append("token leaked into pr_call")
    passed = not problems
    results.append(("genuine-real-path", passed, "; ".join(problems)))
    print(f"{'PASS' if passed else 'FAIL'} genuine real path: "
          f"{'; '.join(problems) or 'SUBMIT, 1 call, pr 42'}")
    return results


def run_matrix_tests(cases, detector_path):
    """Section C: every degraded signal blocks, zero transport calls."""
    results = []

    def variant(name, mutate, expected_reasons, expect="BLOCK",
                lean_bin="lean", base_name="G-PASS"):
        bundle = prepare(load_bundle(base_name), cases)
        if base_name == "G-PASS":
            bundle["pr_target"] = dict(
                genuine_bundle(cases)["pr_target"])
        mutate(bundle)
        transport = FakeTransport()
        client = real_client(transport)
        try:
            record, receipt_path = submit(
                bundle, client, RECEIPTS_DIR,
                detector_path=str(detector_path), lean_bin=lean_bin)
        except Exception as exc:  # noqa: BLE001 - a crash is a failure
            results.append((name, False, "submit raised %r" % (exc,)))
            print(f"FAIL matrix {name}: submit raised {exc!r}")
            return
        receipt = read_receipt(receipt_path)
        problems = []
        if record["decision"] != expect:
            problems.append("decision %s != %s"
                            % (record["decision"], expect))
        if set(record["reasons"]) != set(expected_reasons):
            problems.append("reasons %s != %s"
                            % (sorted(record["reasons"]),
                               sorted(expected_reasons)))
        want_calls = 1 if expect == "SUBMIT" else 0
        if len(transport.calls) != want_calls:
            problems.append("transport calls %d != %d"
                            % (len(transport.calls), want_calls))
        if receipt.get("decision") != expect:
            problems.append("receipt decision %s"
                            % receipt.get("decision"))
        if set(receipt.get("reasons") or []) != set(expected_reasons):
            problems.append("receipt reasons %s"
                            % sorted(receipt.get("reasons") or []))
        text = Path(receipt_path).read_text(encoding="utf-8")
        if TOKEN in text:
            problems.append("token leaked into receipt file")
        passed = not problems
        results.append((name, passed, "; ".join(problems)))
        print(f"{'PASS' if passed else 'FAIL'} matrix {name}: "
              f"{record['decision']} {sorted(record['reasons'])} "
              f"transport {len(transport.calls)}")

    def no_lease(bundle):
        bundle.pop("lease", None)

    def malformed_lease(bundle):
        bundle["lease"]["id"] = "not-a-uuid"

    def inactive_lease(bundle):
        bundle["lease"]["active"] = False

    def expired_lease(bundle):
        bundle["lease"]["expires_at"] = "2020-01-01T00:00:00+00:00"

    def malformed_expires(bundle):
        bundle["lease"]["expires_at"] = "not-a-date"

    def future_expires(bundle):
        bundle["lease"]["expires_at"] = "2099-01-01T00:00:00+00:00"

    def null_reviewer(bundle):
        bundle["substance_review"] = None

    def null_verdict(bundle):
        bundle["substance_review"] = {"verdict": None,
                                      "reviewer_id": "reviewer-neon-1"}

    def missing_reviewer_id(bundle):
        bundle["substance_review"] = {"verdict": "Approved"}

    def solver_reviewer(bundle):
        bundle["substance_review"] = {"verdict": "Approved",
                                      "reviewer_id": "codex"}

    def rejected(bundle):
        bundle["substance_review"] = {"verdict": "Rejected",
                                      "reviewer_id": "reviewer-neon-1"}

    def unclear(bundle):
        bundle["substance_review"] = {"verdict": "Unclear",
                                      "reviewer_id": "reviewer-neon-1"}

    def formal_fail(bundle):
        bundle["formal_check"]["result"] = "fail"

    def sorry(bundle):
        bundle["formal_check"]["sorry"] = True

    def admit(bundle):
        bundle["formal_check"]["admit"] = True

    def bad_axiom(bundle):
        bundle["formal_check"]["axioms"] = list(
            bundle["formal_check"]["axioms"]) + ["Fake.axiom"]

    def noop(bundle):
        return None

    variant("lease-missing", no_lease, ["lease_missing"])
    variant("lease-malformed", malformed_lease, ["lease_id_malformed"])
    variant("lease-inactive", inactive_lease, ["lease_inactive"])
    variant("lease-expired", expired_lease, ["lease_expired"])
    variant("lease-expires-malformed", malformed_expires,
            ["lease_expires_malformed"])
    variant("lease-future-expires", future_expires, [],
            expect="SUBMIT")
    variant("reviewer-null", null_reviewer, ["reviewer_null"])
    variant("reviewer-verdict-null", null_verdict, ["reviewer_null"])
    variant("reviewer-missing-id", missing_reviewer_id,
            ["reviewer_missing"])
    variant("reviewer-is-solver", solver_reviewer, ["reviewer_is_solver"])
    variant("substance-rejected", rejected, ["substance_rejected"])
    variant("substance-unclear", unclear, ["needs_human"])
    variant("formal-fail", formal_fail, ["formal_fail"])
    variant("sorry-present", sorry, ["sorry_present"])
    variant("admit-present", admit, ["admit_present"])
    variant("axiom-outside-allowlist", bad_axiom,
            ["axiom_outside_allowlist:Fake.axiom"])
    variant("mapping-incomplete", noop, ["mapping_incomplete"],
            base_name="M-INCOMPLETE")
    variant("erdos-142-replay", noop,
            ["lease_missing", "reviewer_null", "tautology:S-ENUM-1",
             "tautology:S-ENUM-2", "tautology:S-NOADD-1"],
            base_name="R-142")
    variant("erdos-500-replay", noop,
            ["tautology:S-ENUM-1", "tautology:S-ENUM-3"],
            base_name="R-500")
    variant("f7-suspicious", noop, ["f7_suspicious"],
            lean_bin=str(TESTS_DIR / "stub_lean.sh"))

    # Detector unavailable: no usable detector file.
    bundle = genuine_bundle(cases)
    transport = FakeTransport()
    client = real_client(transport)
    record, receipt_path = submit(bundle, client, RECEIPTS_DIR,
                                  detector_path="/nonexistent/detector.py")
    receipt = read_receipt(receipt_path)
    passed = record["decision"] == "BLOCK" and \
        record["reasons"] == ["detector_unavailable"] and \
        len(transport.calls) == 0 and \
        receipt.get("decision") == "BLOCK"
    results.append(("detector-unavailable", passed,
                    str(record["reasons"])))
    print(f"{'PASS' if passed else 'FAIL'} matrix detector-unavailable: "
          f"{record['decision']} {record['reasons']}")

    # PR client none: blocks with a receipt instead of crashing.
    bundle = genuine_bundle(cases)
    record, receipt_path = submit(bundle, None, RECEIPTS_DIR,
                                  detector_path=str(detector_path))
    receipt = read_receipt(receipt_path)
    passed = record["decision"] == "BLOCK" and \
        record["reasons"] == ["pr_client_unavailable"] and \
        receipt.get("decision") == "BLOCK"
    results.append(("pr-client-none", passed, str(record["reasons"])))
    print(f"{'PASS' if passed else 'FAIL'} matrix pr-client-none: "
          f"{record['decision']} {record['reasons']}")

    # Invalid bundle: empty dict.
    transport = FakeTransport()
    client = real_client(transport)
    record, receipt_path = submit({}, client, RECEIPTS_DIR,
                                  detector_path=str(detector_path))
    receipt = read_receipt(receipt_path)
    passed = record["decision"] == "BLOCK" and \
        set(record["reasons"]) == {"invalid_bundle"} and \
        len(transport.calls) == 0 and \
        receipt.get("decision") == "BLOCK"
    results.append(("bundle-invalid", passed, str(record["reasons"])))
    print(f"{'PASS' if passed else 'FAIL'} matrix bundle-invalid: "
          f"{record['decision']} {record['reasons']}")

    # Already submitted: current_state past verified_locally.
    bundle = genuine_bundle(cases)
    bundle["current_state"] = "submitted"
    transport = FakeTransport()
    client = real_client(transport)
    record, receipt_path = submit(bundle, client, RECEIPTS_DIR,
                                  detector_path=str(detector_path))
    receipt = read_receipt(receipt_path)
    passed = record["decision"] == "BLOCK" and \
        record["reasons"] == ["already_submitted"] and \
        len(transport.calls) == 0 and \
        receipt.get("decision") == "BLOCK"
    results.append(("already-submitted", passed, str(record["reasons"])))
    print(f"{'PASS' if passed else 'FAIL'} matrix already-submitted: "
          f"{record['decision']} {record['reasons']}")
    return results


def run_failure_tests(cases, detector_path):
    """Section D: a failed PR call fails closed."""
    results = []
    for name, transport in (
            ("pr-failure-raise",
             FakeTransport(error=ConnectionError("boom"))),
            ("pr-failure-500",
             FakeTransport(status=500, payload={"message": "boom"}))):
        bundle = genuine_bundle(cases)
        client = real_client(transport)
        record, receipt_path = submit(bundle, client, RECEIPTS_DIR,
                                      detector_path=str(detector_path))
        receipt = read_receipt(receipt_path)
        problems = []
        if record["decision"] != "BLOCK":
            problems.append("decision %s" % record["decision"])
        if "pr_call_failed" not in record["reasons"]:
            problems.append("reasons %s" % record["reasons"])
        if record["pr_call"] is not None:
            problems.append("record claims a pr_call")
        if record["completion_state"] != "verified_locally":
            problems.append("completion_state %s"
                            % record["completion_state"])
        if receipt.get("decision") != "BLOCK":
            problems.append("receipt on disk still says %s"
                            % receipt.get("decision"))
        if "pr_call_failed" not in (receipt.get("reasons") or []):
            problems.append("receipt reasons %s"
                            % receipt.get("reasons"))
        if receipt.get("pr_call") is not None:
            problems.append("receipt on disk claims a pr_call")
        if receipt.get("completion_state") != "verified_locally":
            problems.append("receipt completion_state %s"
                            % receipt.get("completion_state"))
        attempt = receipt.get("pr_attempt") or {}
        if attempt.get("status") != "failed":
            problems.append("pr_attempt %s" % attempt)
        if "_BLOCK_" not in Path(receipt_path).name:
            problems.append("receipt filename %s still says SUBMIT"
                            % Path(receipt_path).name)
        old_name = Path(receipt_path).name.replace("_BLOCK_", "_SUBMIT_")
        if (RECEIPTS_DIR / old_name).exists():
            problems.append("stale _SUBMIT_ receipt file still on disk")
        if len(transport.calls) != 1:
            problems.append("transport attempts %d"
                            % len(transport.calls))
        if len(client.calls) != 0:
            problems.append("client claims %d completed calls"
                            % len(client.calls))
        if TOKEN in Path(receipt_path).read_text(encoding="utf-8"):
            problems.append("token leaked into receipt file")
        passed = not problems
        results.append((name, passed, "; ".join(problems)))
        print(f"{'PASS' if passed else 'FAIL'} failure {name}: "
              f"{'; '.join(problems) or 'BLOCK pr_call_failed'}")
    return results


def run_payload_tests(cases, detector_path):
    """Section E: payload validation fails closed."""
    results = []

    def mutate(name, change, expect_reason="pr_target_incomplete"):
        bundle = genuine_bundle(cases)
        change(bundle)
        transport = FakeTransport()
        client = real_client(transport)
        record, receipt_path = submit(bundle, client, RECEIPTS_DIR,
                                      detector_path=str(detector_path))
        receipt = read_receipt(receipt_path)
        passed = record["decision"] == "BLOCK" and \
            record["reasons"] == [expect_reason] and \
            len(transport.calls) == 0 and \
            receipt.get("decision") == "BLOCK"
        results.append((name, passed, str(record["reasons"])))
        print(f"{'PASS' if passed else 'FAIL'} payload {name}: "
              f"{record['decision']} {record['reasons']}")

    mutate("payload-missing-head",
           lambda b: b["pr_target"].pop("head"))
    mutate("payload-missing-title",
           lambda b: b["pr_target"].pop("title"))
    mutate("payload-malformed-repo",
           lambda b: b["pr_target"].update({"repo": "noslash"}))
    return results


def run_hygiene_tests():
    """Sections F and H: token hygiene and import hygiene."""
    results = []
    text = ""
    for path in sorted(RECEIPTS_DIR.glob("*.json")):
        text += path.read_text(encoding="utf-8")
    passed = TOKEN not in text
    results.append(("token-hygiene-receipts", passed,
                    "token found in receipts" if not passed else ""))
    print(f"{'PASS' if passed else 'FAIL'} hygiene token in receipts: "
          f"{'absent' if passed else 'PRESENT'}")

    import re
    problems = []
    package = ("submitter.py", "lean_map.py", "f7.py", "pr_client.py")
    for filename in package:
        content = (HERE / filename).read_text(encoding="utf-8")
        imported = re.findall(
            r"^\s*(?:import|from)\s+([a-zA-Z_][a-zA-Z0-9_.]*)",
            content, re.M)
        top = {name.split(".")[0] for name in imported}
        if filename != "pr_client.py" and "urllib" in top:
            problems.append("%s imports urllib" % filename)
        for bad in ("socket", "requests", "http"):
            if bad in top:
                problems.append("%s imports %s" % (filename, bad))
        if filename in ("submitter.py", "lean_map.py", "pr_client.py") \
                and "subprocess" in top:
            problems.append("%s imports subprocess" % filename)
        for bad in ("eval(", "exec("):
            if bad in content:
                problems.append("%s contains %r" % (filename, bad))
    pr_client_imports = re.findall(
        r"^\s*(?:import|from)\s+([a-zA-Z_][a-zA-Z0-9_.]*)",
        (HERE / "pr_client.py").read_text(encoding="utf-8"), re.M)
    pr_client_top = {name.split(".")[0] for name in pr_client_imports}
    if "urllib" not in pr_client_top:
        problems.append("pr_client.py does not import urllib")
    if "api.github.com" not in \
            (HERE / "pr_client.py").read_text(encoding="utf-8"):
        problems.append("pr_client.py has no api.github.com base")
    for filename in ("submitter.py", "lean_map.py", "f7.py",
                     "run_tests.py"):
        if "api.github.com" in (HERE / filename).read_text(
                encoding="utf-8"):
            problems.append("%s contains api.github.com" % filename)
    # Scan the test file outside this hygiene function itself: the
    # check's own string literals name the strings it looks for, so
    # scanning them would flag the check, not the tests.
    test_lines = (HERE / "run_tests_job4.py").read_text(
        encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(test_lines)
                 if line.startswith("def run_hygiene_tests():"))
    end = next(i for i, line in enumerate(test_lines)
               if i > start and line.startswith("def "))
    scan_lines = test_lines[:start] + test_lines[end:]
    for line in scan_lines:
        # The test file may name the expected URL once, in the
        # EXPECTED_URL constant it asserts the transport was called
        # with. Any other mention is a failure.
        if "api.github.com" in line and \
                not line.strip().startswith("EXPECTED_URL"):
            problems.append("test file names api.github.com outside "
                            "EXPECTED_URL: %s" % line.strip()[:80])
        if "GitHubPRClient(" in line and "transport=" not in line:
            problems.append("real client built without a transport: %s"
                            % line.strip()[:80])
        if "urlopen(" in line:
            problems.append("test file calls urlopen: %s"
                            % line.strip()[:80])
    passed = not problems
    results.append(("import-hygiene", passed, "; ".join(problems)))
    print(f"{'PASS' if passed else 'FAIL'} hygiene imports: "
          f"{'; '.join(problems) or 'clean'}")
    return results


def run_compatibility_test():
    """Section I: the Job 3 ClearedForPR construction shape works."""
    results = []
    try:
        ClearedForPR({"decision": "SUBMIT"}, {"problem_id": "x"})
        passed = True
        detail = "ok"
    except Exception as exc:  # noqa: BLE001 - any error is a failure
        passed = False
        detail = "raised %r" % (exc,)
    results.append(("cleared-compat", passed, detail))
    print(f"{'PASS' if passed else 'FAIL'} compat ClearedForPR "
          f"Job 3 shape: {detail}")
    return results


def run_regression_test():
    """Section G: the unchanged Job 3 suite passes, 30/30."""
    proc = subprocess.run(
        [sys.executable, "run_tests.py"],
        cwd=str(HERE), capture_output=True, text=True, timeout=300)
    passed = proc.returncode == 0 and \
        "total: 30/30 tests pass" in proc.stdout
    detail = proc.stdout.strip().splitlines()[-1] if proc.stdout else \
        proc.stderr.strip()[-200:]
    print(f"{'PASS' if passed else 'FAIL'} regression Job 3 suite: "
          f"{detail}")
    return [("job3-regression-30-30", passed, detail)]


def main():
    detector_path, cases_path = resolve_detector_files()
    cases = load_cases(cases_path)
    if RECEIPTS_DIR.exists():
        shutil.rmtree(RECEIPTS_DIR)
    RECEIPTS_DIR.mkdir(parents=True)
    for script in ("stub_lean.sh", "stub_lean_always_pass.sh"):
        os.chmod(TESTS_DIR / script, 0o755)
    all_results = []
    all_results.extend(run_boundary_tests(cases, detector_path))
    all_results.extend(run_genuine_test(cases, detector_path))
    all_results.extend(run_matrix_tests(cases, detector_path))
    all_results.extend(run_failure_tests(cases, detector_path))
    all_results.extend(run_payload_tests(cases, detector_path))
    all_results.extend(run_hygiene_tests())
    all_results.extend(run_compatibility_test())
    all_results.extend(run_regression_test())
    total = len(all_results)
    passed = sum(1 for _name, ok, _why in all_results if ok)
    print(f"total: {passed}/{total} tests pass")
    with open(RESULTS_PATH, "w") as handle:
        json.dump({
            "detector_version": "0.1.0",
            "submitter_version": "0.2.0",
            "results": [{"name": name, "passed": ok, "detail": why}
                        for name, ok, why in all_results],
            "total_passed": passed,
            "total": total,
        }, handle, indent=2)
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
