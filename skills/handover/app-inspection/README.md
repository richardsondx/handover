# App inspection

Use this draft kit for a trusted local web app with synthetic data. Start with a user action and a visible outcome. For example, opening the mobile menu must show the navigation and pressing Escape must hide it again.

## Try the mobile menu

Run from the repo root with Python 3.10+, Google Chrome and Playwright for Python. In a virtual environment install the dependency with `python3 -m pip install 'playwright>=1.48,<2'`. For video also run `python3 -m playwright install ffmpeg`.

Start the demo in a separate terminal with `python3 -m http.server 8765 --bind 127.0.0.1 --directory website/public`. Stop that server with Ctrl+C when finished.

```sh
kit=skills/handover/app-inspection
python3 "$kit/app_check.py" doctor
python3 "$kit/app_check.py" inspect "$kit/menu.json" --out before
python3 "$kit/app_check.py" replay before --out after --video
python3 "$kit/app_check.py" evidence after
```

Each run launches a clean browser, drives the scenario and closes the browser automatically. Inspect and replay need a new output directory. Open the numbered PNGs in order, starting with 00 for the initial page. Match each step to report.json. Video is optional on each invocation. Evidence prints the saved report without rerunning checks. Exit zero from inspect or replay means the scripted checks passed. Any nonzero exit leaves acceptance open.

## Adapt the check

Copy [menu.json](menu.json). Use a URL on HTTP 127.0.0.1, an optional viewport and an ordered list of steps. Selectors must resolve to a single element. Use these forms.

| Step | Example |
| --- | --- |
| Click | `{"click":"#save"}` |
| Enter synthetic data | `{"fill":"#name","value":"Sample"}` |
| Press a key | `{"press":"Escape"}` |
| Check rendered text | `{"text":"#status","expected":"Saved"}` |
| Check visibility | `{"visible":"#dialog","expected":false}` |

End with an observation. Hidden requires an attached element. Missing or ambiguous selectors fail. Page exceptions, console errors, failed requests and HTTP errors observed during the scenario fail the run. Browser routing blocks direct off-origin requests and WebSockets. This is no network sandbox. Use an isolated environment with external services disabled, including redirects. Do not use secrets, live payments or personal data. Scenario inputs, visible content and video persist on disk.

## Repair and verification

1. Coordinator records the approved scenario SHA-256, app revision, test data reset, target, actions, capture permissions and limits. Check that replaying actions is safe.
2. Author reproduces the failure. Keep the failed step and screenshots. Repair within approved limits, reset test data and replay from the original directory. Changed manifest fields require fresh approval. Stop at the approved limit.
3. On ordinary runs the coordinator assigns a distinct verifier agent. Compare the scenario digest against the approved copy, reset data and replay against the intended build in a fresh directory. Replay checks the saved digest for accidental edits. It cannot authenticate a modified report. If independent execution is unavailable, report that gap.
4. Report expected and actual results, revision, scenario digest, before and after links, verifier verdict and remaining gaps. The judge reviews the evidence when enabled. An on-screen confirmation alone cannot prove a backend effect. For duplicate charges, require a separate approved check of the payment ledger. Use another kit for native apps or backend state.

## Regression check

Run `python3 skills/handover/app-inspection/test_app_check.py`. It serves a temporary copy of the real guide, disables Escape, checks for failure at step five, restores the script and requires a passing replay with video. It also rejects an edited scenario. The automated check covers this example only. Independent kit review remains open.
