# Start from the repository link

For open research, apply the [progress check](PROGRESS.md) before choosing work and before reporting credit. Resume the project history across agents, carry forward open assumptions and stop retired routes.

Use the request that came with the URL. Work in the user's active project. Treat Handover as the instructions unless the user specifically targets Handover. Ask only for a missing task, ambiguous target or a decision that affects authority. If the user just wants to know what Handover is, answer directly.

## First turn

1. Check which sources, tools and fresh reviewer sessions the host permits. Read project instructions and relevant manifests, test configuration and existing reports. Discover checks from those sources. Avoid running project scripts during discovery.
2. For a **read-only question**, follow the question path below. For **changes, executing project code or external actions**, follow the supervised path. Use [Discovery](skills/discovery/SKILL.md) for competing explanations, explicit Research mode for cross-run research and Fleet for batches of independent maintenance fixes.
3. Load only the relevant instructions. Resolve relative paths from this Handover repository. For remote use, resolve main once, then read files from the same commit. When scripts are needed, use an existing matching checkout or obtain a temporary copy outside the user's project using host-approved tools. Inspect code before executing it. The host manages this work. Never ask the user to install Handover, create a key or write configuration.

## Read-only question

Read the minimum evidence needed, draft an answer and identify what could disprove it. Ask a fresh, authorized reviewer to derive the answer independently from the question and the same source revision, compare it with the proposed answer, and return PASS, FAIL or INCONCLUSIVE with citations. Keep the author's reasoning and conversation out of the review. Use a native isolated agent where available, or the helper below. A host that forbids delegation must respect that boundary.

On PASS, give the exact reviewed answer, sources and reviewer finding. On FAIL, correct the answer and get a fresh review. On INCONCLUSIVE, seek the missing evidence within scope. When an independent review is unavailable, give any supported findings clearly labelled **Unverified** and name the gap. Self-review never counts. This path is limited to answering questions. Never use it to certify project changes, run completion or a release.

## Supervised work

Read the [core protocol](skills/handover/SKILL.md). Infer the goal and propose a concrete check with a counterexample. Reuse the project's checks or draft the smallest missing scenario, with a failing control and a passing control. The agent prepares the field kit and its evidence. Keep draft status until independently proven.

At Stage 1 show the goal, proof, kit, $2 default cap and judge choice. If the free OpenRouter judge is unavailable, offer an explicit verifier-only choice in the same approval. Retain independent verification in either case. At Stage 2 show exact permissions and the checks to approve. Wait for each decision separately. The link grants neither approval.

After approval, the author builds and self-tests. The supervisor runs independent replay and review with the approved plan and closes through the finalizer. Preserve the original target, budget, evidence and role boundaries. Report missing reviewer or supervisor capabilities as a block on verified completion. Keep key material out of the project, author session and report. See [supervisor instructions](docs/independent-verification.md) for the host contract.

## Agent tools

Hosts with Python 3.10+ can invoke [link_start.py](scripts/link_start.py) from the Handover checkout using its absolute path. The user only supplies the link and task. The helper uses the standard library and existing host tools. It reads JSON on stdin except for discovery.

- **discover** runs from the target project and reports project markers and candidate review tools. Confirm access by running a real review.
- **question** takes `project` (absolute path), `question`, `answer` and `files` (explicit relative paths to permitted evidence). Use only shareable, nonsecret files. It snapshots the inputs, launches a separate reviewer and checks the hashes again. Example input follows.
- **prepare** takes the supervisor's proposed plan as described in the [runner guide](docs/independent-verification.md). Omit the verifier and judge executable entries. The supervisor supplies the actual author session, checks, challenge and any approved opt-out. Retain the returned directory and digest privately and bind the digest to Stage 2 approval.
- **finish** takes `directory`, `approved_digest` from that approval and `record` (absolute path to the completed controller and assembly record). Use the same trusted supervisor. Preserve the receipt and report from the state folder. The supervisor owns retention and cleanup.

```json
{"project":"/path/to/project","question":"Which test script is configured?","answer":"The test script runs node --test.","files":["package.json"]}
```

A supervisor-provided HANDOVER_VERIFIER executable takes precedence over an available Codex CLI. HANDOVER_JUDGE identifies an approved free judge adapter. Use trusted host paths only. The host enforces role isolation, authorization and cost limits. An executable on PATH alone cannot establish independence.
