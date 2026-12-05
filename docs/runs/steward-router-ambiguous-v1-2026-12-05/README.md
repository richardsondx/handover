# Steward Stage 3: Routed Decision-Rule Material - Overall Results

## Verdict

- Verdict: PASS on both fresh sets. The router with the new material beat the silent baseline on the test set and again on the confirmation set, with no material change between the sets.
- Combined: Arm C2 solved 40 of 40 tasks. Arm A solved 20 of 40. Discordant pairs: 20 wins, 0 losses.

## Per-set counts

| Set | Stratum | Arm A | Arm C2 | C2 wins | C2 losses |
|---|---|---|---|---|---|
| Set 1 (test) | Ambiguous, 10 | 0 | 10 | 10 | 0 |
| Set 1 (test) | Clear, 10 | 10 | 10 | 0 | 0 |
| Set 1 (test) | Overall, 20 | 10 | 20 | 10 | 0 |
| Set 2 (confirmation) | Ambiguous, 10 | 0 | 10 | 10 | 0 |
| Set 2 (confirmation) | Clear, 10 | 10 | 10 | 0 | 0 |
| Set 2 (confirmation) | Overall, 20 | 10 | 20 | 10 | 0 |

## What the material is

- Three short decision rules, 538 characters, no process steps, no ladder prose. The full text sits in material.md.
- The rules fire only when the sealed ambiguity signal fires: at least 2 of near balance (ratio at most 1.5), the regime default fails, and exactly 1 menu method solves.
- On clear tasks the router stays silent. The Arm C2 brief on a clear task is the Arm A brief, word for word.

## Why this passed where Stage 2 failed

- Stage 2 routed ladder process prose. It lost ground on ambiguous tasks: silent 6 of 10, router 5 of 10.
- This material names one method and one mechanism. It does not ask the proposer to run steps.
- On every ambiguous task in both sets, the routed rule produced the one solving method. On every clear task, silence kept the baseline result.

## Honest limits

- One engine, one task family: the Heureka estimation menu for the 2 by 2 Z2 lattice gauge theory.
- The ambiguous tasks in both sets each had exactly one solving method, and it was the method the rule names. The test shows the router plus rule beats silence on this family. It does not show the rule helps on a family where the solving method differs.
- The clear stratum in both sets was deep-electric only, as in Stage 2 and the Dec 4 runs. No deep-magnetic clear task exists in this menu.
- Baseline proposers in these two sets solved 0 of 20 ambiguous tasks. In Stage 2 the silent baseline solved 6 of 10 ambiguous tasks. Baseline strength varies by batch, and the discordant counts in these sets are as large as they can be for that reason.

## Files

- material.md: the sealed material.
- test-spec.md: the sealed spec, written before any call.
- set1/ and set2/: task selection, briefs, raw logs, results.csv, stats.json, results.md, judge.md per set.
- router-chart.png: the chart, drawn only from the two results.csv files through the two stats.json files.
- External spend for the whole run: $0. Calls: 80 proposer calls, plus 2 judge calls, plus re-runs of calls that failed at bootstrap with no result recorded.
