# Independent verification

![The verifier tests a fresh copy. The judge checks the scope of the proof.](images/verification.svg)

**Migration for supervisors.** Successful closes through `scripts/finalize_run.py` now require `verification.json` in the same state directory. Previous success records alone will be blocked. Progress and valid stop reports retain their existing paths. Keep the scripts and skill together. Fleet still samples individual PRs. This gate applies at run closure.

## What would convince you?

A menu should close when someone presses Escape. A verifier can check that directly. A checkout page saying “Paid” cannot establish how many charges were recorded. To verify that claim, compare the transaction count in a trusted export from the same test run. A file supplied by the author alone may be misleading.

Before work starts, the coordinator asks what could go wrong even if every planned check passes. Record that challenge and identify the evidence that distinguishes success from failure. A required check belongs in the initial list. Reserve additional checks for uncertainty discovered during review.

## Start from a link

The user can paste the repository URL and their task. The agent follows [START.md](../START.md) and discovers local capabilities. For a read-only question, a fresh host reviewer or the question helper checks the proposed answer against the selected files. This gives an answer with a review finding. A verified execution report requires the full process below.

On a supported host the supervisor calls [link_start.py](../scripts/link_start.py) with the prepare and finish actions. These handle executable discovery, hashing, private key creation and invocation of both runners. Use a supervisor-controlled environment and keep the returned digest with the approved plan. Codex requires an existing authenticated CLI. The optional judge needs the host’s approved adapter or an explicit opt-out. The manual equivalents below document what the host does.

## Prepare the run

1. Use a private state directory and a fresh supervisor key per run. Keep keys and trusted executables outside the delivered directory. Use Python 3.10 or later. For browser checks install [the inspection dependencies](../skills/handover/app-inspection/README.md).
2. At approval, pin the request and target from the controller record, the supervisor's author session ID, deliverable directory, checks, role programs, retry limit and timeouts. Record the approved plan digest outside the author's workspace. The supervisor must control both the digest and the key. Never accept a command or digest proposed by an untrusted artifact without review.
3. Have the author self-test. For a UI change, run the inspection kit against the candidate first. The independent runner makes a fresh copy and starts a separate browser. Supply the final candidate controller and assembly record, including its evidence, to the runner. The reviewers must evaluate the delivered version. If a repair invalidates any upstream record, regenerate the record and verify again before release.

Example supervisor plan for a local static web build, with placeholders for the actual paths and hashes. The sample verifies only that a menu opens and closes.

```json
{
  "original_request": "Open the mobile menu and close it with Escape",
  "target_pin": "menu-v1",
  "author": "host-build-session-42",
  "artifact": "/absolute/path/to/public",
  "checks": [{
    "kind": "web",
    "scenario": {
      "url": "http://127.0.0.1:8765/guide.html",
      "viewport": {"width": 390, "height": 844},
      "steps": [
        {"visible": "#nav", "expected": false},
        {"click": "#menu"},
        {"visible": "#nav", "expected": true},
        {"press": "Escape"},
        {"visible": "#nav", "expected": false}
      ]
    }
  }],
  "challenge": "Could the button change while navigation stays visible?",
  "verifier": {"mode": "codex", "path": "/absolute/path/to/codex", "sha256": "approved executable SHA-256"},
  "judge": {"path": "/absolute/path/to/host-judge", "sha256": "approved executable SHA-256"},
  "repairs": 0,
  "timeout": 120,
  "video": true
}
```

The runner maps the sample loopback origin to an ephemeral port. Use only synthetic data, a static export and a trusted isolated environment. Every file in the delivery directory is available to the local server. Exclude credentials, state, version control metadata and symlinks. Keep the directory stable while verifying and delivering.

Other measurements work without Chrome. File paths are relative to the snapshot.

- `{"kind":"json","file":"ledger.json","fields":["checkout","charge_count"],"expected":1}` checks an exact JSON value. Use integer indexes for arrays.
- `{"kind":"file","file":"result.bin","expected":"approved SHA-256"}` checks exact bytes. A digest alone cannot prove the meaning of the file.
- Routine records for the adaptive acceptance checker also need a nonempty `checks[].expected_result` string matching the observation exactly, a proving outcome and no open assumptions. This checks consistency. Only the independent runner can issue the completion receipt.

## Run and release

From the checkout root, compute the canonical plan digest **during approval** and keep it with the supervisor.

```sh
PYTHONPATH=scripts python3 -c 'import json, provenance_lib as p; print(p.content_hash(json.load(open("plan.json"))))'
```

Use the saved digest, the existing per-run key file containing 32 random bytes encoded as hex, and the same state directory for both commands.

```sh
python3 scripts/verify_run.py --record run.json --plan plan.json \
  --plan-sha "$APPROVED_SHA" --state-dir "$STATE" --key-file "$KEY" &&
python3 scripts/finalize_run.py run.json --state-dir "$STATE" --key-file "$KEY"
```

Open the resulting `final-report.md` for review reasons and evidence links. The HMAC binds the receipt to the plan, exact run record, checks, reviews, artifact files and all attempts. The finalizer recomputes the hashes. Keep the supervisor's original receipt hash for audit. Never reuse a verification directory or release an old report after a failed check.

## Roles and retries

- **Verifier** runs after the independent measurements. Codex mode starts an ephemeral read-only Codex CLI session with the approved request, checks, challenge, snapshot and evidence paths. It needs an authenticated local CLI and approved model access. Generic process mode supports other hosts.
- **Judge** runs after a verifier pass. Supply a host adapter for the approved free OpenRouter judge. No credentials are bundled or passed through the plan. Only an explicit Stage 1 opt-out allows `"judge_off_approved":true` in place of the judge. Missing required reviews block release.
- **Repair** is optional. Supply a supervisor-approved `repair` executable entry of the same form as the judge and set `repairs` from 1 to 10 within the authorized budget. A demonstrated mismatch or verifier failure sends the failed evidence back to the author. A successful repair triggers a fresh full replay. Exhaustion stops the loop.
- **Inconclusive** or a judge rejection calls for better evidence. If the plan includes `additional_checks`, the runner adds those checks once and reruns the full list with fresh reviews. Otherwise replan. Missing inputs and tool errors also block completion. Reapprove changes to methods, scope or limits.

A process adapter is a trusted executable invoked directly in a temporary working directory. It receives one JSON object on stdin and returns only `{"verdict":"PASS","reason":"specific observation"}`, with FAIL and INCONCLUSIVE also supported. Review input includes role, generated session ID, request, target, challenge, checks, snapshot and evidence paths, evidence hashes and earlier reviews. The repair adapter receives the writable artifact path, failure, evidence directory and checks. Process adapters get only a minimal PATH. Provide approved services through the host adapter. The timeout is per invocation. The host enforces aggregate spend and process isolation.

**Trust boundary.** The runner separates launches, detects changed inputs and signs results. The host must authenticate the original author, isolate the key, enforce access and ensure adapters create genuinely fresh sessions. A new process cannot prove a remote model's identity. Anyone controlling the signing key or adapter can defeat those guarantees. Do not run untrusted programs with supervisor privileges.

## Reproduce the tests

```sh
HANDOVER_BROWSER_TEST=1 python3 -m unittest discover -s scripts
python3 skills/handover/app-inspection/test_app_check.py
```

The browser test breaks Escape in a temporary copy of the guide, repairs it, records the replay, rejects an edited screenshot and then closes with intact evidence. Tests use local role fixtures, including a Codex protocol fixture. They do not call a live model.
