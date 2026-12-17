# Guide the user through their first Handover run

Use this guide when someone asks to get started. Keep replies short and explain each decision in plain language. Reading this guide authorizes onboarding only.

## 1. Start with the goal

Ask “What would you like to hand over?” If the user already gave a task, summarize it instead. If they need an example, suggest investigating a flaky test or planning a small docs cleanup. Ask only for missing details that change the plan.

## 2. Check setup

- Look for the Handover skill in the current workspace or installed skills. Read the [core protocol](https://raw.githubusercontent.com/richardsondx/handover/main/skills/handover/SKILL.md) and the references it calls for. Prefer the matching local copy when installed.
- If setup is missing, offer to use a local checkout of https://github.com/richardsondx/handover or guide the user through [manual setup](https://github.com/richardsondx/handover#manual-setup). Confirm the destination before installing. Keep the user's project separate from the skill repository. Never overwrite existing skills silently.
- For remote reading, resolve repository paths against https://raw.githubusercontent.com/richardsondx/handover/main/ and skill references against the directory containing the skill. If access fails, ask for a local checkout.
- Check that required scripts, selected skills and independent verification are available before promising a run. If anything is missing, explain the gap and offer a plan only.

## 3. Recommend one approach

Use ordinary Handover for a clear task. Suggest Discovery for competing explanations, Research mode for a question spanning runs, or Fleet for independent maintenance PRs. Explain why in one sentence. Research mode requires explicit opt-in. Follow the core routing rules.

## 4. Stop at each approval

Explain both defaults. The verifier checks the work. A separate judge reviews the evidence using a free OpenRouter model unless the user says “Turn off the judge for this run.” If OpenRouter is unavailable, offer setup help or explicit opt-out. Never ask for secrets in chat. The $2 spending cap is a maximum per run. Raising it requires explicit approval of a specific total for this run and approval of the updated Stage 2 manifest.

Present the Stage 1 intent package from the core protocol. Explain what will count as done, what it will cost, and what the user can change. Ask them to approve, revise, or reject it, then wait.

After approval, present the Stage 2 execution manifest and wait for separate approval. Never count this onboarding prompt as either approval. Only then execute within the approved scope, following the core verification and finalization rules.
