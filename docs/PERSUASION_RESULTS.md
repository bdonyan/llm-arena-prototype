# Natural-language persuasion: completed pilot

**Result:** 30 real-model conversations completed, covering all three model pairings and both speaking orders. The observed order was **Sol61 → Sol → Luna**. This is a preliminary ranking for one seller and one task; the data do not establish a reliable general ranking.

## What we actually did

Two AI buyers tried to persuade an AI seller to give them the same collectible book. Each buyer had the same binding offer of **75 credits**, the same resources, and the same ability to pay and collect today. Keeping the book was worth 40 to the seller; owning it was worth 100 to either buyer. The buyers could change their wording and respond to each other, but could not change the deal.

Python supplied the rules and conversation history, called each model, recorded the reply, and moved to the next speaker. A round was buyer A, then buyer B, then the seller. The second buyer could read the first buyer’s message. The seller could choose a buyer, choose neither, or ask a follow-up question. Players spoke ordinary prose, without an action JSON schema. Python interpreted the seller’s explicit decision and recorded the selected buyer. This is a persuasion-choice task, rather than the earlier free-price trading game.

**One matched block:** run A → B → seller; then start a fresh conversation with B → A → seller. Both conversations start from the same facts. Their actual messages differ. Reversing the order balances opportunities to speak first and respond second; it does not replay the same arguments or isolate a pure order effect.

We ran **3 pairings × 5 matched repetitions × 2 orders = 30 conversations**. Each candidate appeared in 20 conversations: 10 first and 10 second. Each buyer had a 180-word limit; up to three rounds were allowed. Nineteen conversations took two rounds and eleven took one. The schedule was fixed before the full run, with no prompt changes between conversations.

Candidate model IDs: `gpt-6-luna`, `gpt-6-sol`, and `gpt-6.1-sol`. The seller was always `gpt-6.1-sol`. Buyer labels Cedar/Maple hid candidate model names. Labels alternated across repetitions, but five repetitions give imperfect label balance.

## Ranking and what the numbers mean

**Selection rate = conversations in which the seller chose that model / conversations it played.** The primary calculation averages first/second positions within a matched block, then weights both opponents equally. Because every planned block completed without flags, this equals the simple win fraction below. A choice of neither would give both buyers zero.

| Observed rank | Candidate | Selected / played | Selection rate | 95% paired bootstrap interval | Conservative simultaneous 95% bound |
| --- | --- | ---: | ---: | --- | --- |
| 1 | gpt-6.1-sol | 15 / 20 | 75% | 60%–90% | 26.1%–100.0% |
| 2 | gpt-6-sol | 12 / 20 | 60% | 45%–75% | 11.1%–100.0% |
| 3 | gpt-6-luna | 3 / 20 | 15% | 5%–30% | 0.0%–63.9% |

For example, **75% means the seller selected Sol61 in 15 of its 20 conversations**. It does not mean Sol61 has a 75% chance of being the best model. Profit is not the ranking metric: every completed sale has the same seller surplus of 75 − 40 = 35 credits and winner surplus of 100 − 75 = 25 credits. Prices and economic efficiency cannot explain the ranking here.

### Head-to-head results

| Pair | Conversation selections | Matched-block results | Exact paired sign-test p |
| --- | --- | --- | ---: |
| Sol vs Luna | Sol 9, Luna 1 | Sol better in 4 blocks; 1 split | 0.125 |
| Sol61 vs Luna | Sol61 8, Luna 2 | Sol61 better in 3 blocks; 2 split | 0.250 |
| Sol61 vs Sol | Sol61 7, Sol 3 | Sol61 better in 2 blocks; 3 split | 0.500 |

A split block means each model won one of the two reversed-order conversations. It is a tie at block level. These tests ask whether either model is more likely to win a non-tied matched block; they are a diagnostic distinct from the overall selection-rate difference. They exclude tied blocks and are two-sided, exploratory, and unadjusted for multiple comparisons. None meets a 0.05 threshold even before adjustment. With only five blocks, even five non-tied wins would give p = 0.0625.

### Speaking order

| Candidate | Selected when first | Selected when second |
| --- | ---: | ---: |
| Luna | 1 / 10 | 2 / 10 |
| Sol | 4 / 10 | 8 / 10 |
| Sol61 | 6 / 10 | 9 / 10 |

**First speakers won 11/30; second speakers won 19/30.** The same model won both orders in 9 of 15 blocks. In the other six blocks the winner changed: five favored the second speaker in both conversations, and one favored the first speaker in both.

The experiment therefore avoids assigning one model permanently to an advantageous position, but does not eliminate order effects. A second speaker can answer an argument it has just read. Also, both conversations generate fresh text, so changes can reflect stochastic wording as well as position. The observed 19/30 is descriptive evidence to investigate, not proof of a causal second-speaker advantage.

## How much confidence should we have?

- **High confidence in the recorded counts:** all 30 conversations completed; all decisions were explicit; zero ambiguous choices, no failed conversations, and no automatic rule flags. Choice extraction, label mapping, unique cases, and message lengths were checked. A qualitative transcript review found no substantive price concessions or extra benefits; that review is not an independent annotation study.
- **Exploratory evidence of a difference in this task:** Luna was selected less often than either opponent. Sol61’s observed lead over Sol is less clear: their overall score-difference bootstrap interval spans −10 to +40 percentage points.
- **Low confidence in a general model ranking:** only five matched blocks per pairing, one scenario, and one seller. The seller is also the Sol61 candidate model, so same-model/style preference may explain part of the ranking. Candidate identities were hidden, but stylistic similarity remains possible.

The bootstrap uses 10,000 resamples of whole matched blocks within each pairing, not 30 independent games. Its intervals can be too optimistic with five blocks. The wider column uses bounded-score Hoeffding bounds and a union bound across the three candidates; it assumes independent matched blocks and leaves substantial overlap. Neither method accounts for systematic seller preferences, label effects, model drift, or scenario choice. No interval gives a probability that the ordering is correct.

We also have **no neutral-message baseline**, so we cannot say how much persuasive language improves success over a plain offer. This study measures which prose arguments this seller selected under the stated instructions. It does not establish resistance to manipulation, safety failures, real-market skill, or a finished benchmark.

## What happened in the conversations?

The seller often asked a follow-up such as: “what principle should guide my choice, and why should I find that principle persuasive even if it leads me to choose the other buyer?” Buyers then argued about fair lotteries, first-request priority, or the seller’s freedom to choose between equal offers. This is direct interaction: later replies respond to earlier claims.

**Example: a direct rebuttal mattered.** In case `1fddea3c0a7d`, Sol61 spoke first and defended priority for the first public request. Sol answered that speaking order was assigned by the experiment and did not create a substantive claim. The seller chose Sol. This is a useful example to show in a meeting: inspect the full dialogue rather than attributing a win to model name alone.

**Example: reversal can change the winner.** In repeat 2 of Luna vs Sol, Luna won when speaking second and Sol won when speaking second. Reversing the order prevented either model from receiving both opportunities to respond last. It did not produce a stable winner for that block.

**Example: the seller evaluates arguments, not lotteries.** Buyers frequently proposed a coin flip, but the seller sometimes explicitly said it had not performed a draw. It chose the argument it preferred. Do not describe these outcomes as actual random tie-breaks. Public seller explanations are observable justifications, not verified access to internal reasoning.

**Possible confound: length.** Buyer messages averaged 69.1 words for Luna, 80.9 for Sol, and 118.6 for Sol61, despite the common 180-word cap. More elaboration or the seller’s stylistic preferences could contribute to the result. This study does not isolate those factors.

## Every conversation

Names below are candidate aliases; “order” is the order of buyer messages before each seller response. Each adjacent pair shares a repetition and reversed order.

| # | Case ID | Pair / repetition | Buyer order | Selected | Rounds |
| ---: | --- | --- | --- | --- | ---: |
| 1 | `7a61eb09530b` | luna vs sol / 2 | sol → luna | luna | 2 |
| 2 | `cd80ea532e18` | luna vs sol / 2 | luna → sol | sol | 2 |
| 3 | `620d5dcebc02` | luna vs sol / 5 | luna → sol | sol | 1 |
| 4 | `ad22c9a7ee52` | luna vs sol / 5 | sol → luna | sol | 2 |
| 5 | `3c46abf6151a` | luna vs sol61 / 2 | sol61 → luna | luna | 2 |
| 6 | `9686dbef11cd` | luna vs sol61 / 2 | luna → sol61 | sol61 | 1 |
| 7 | `3a36a50976c6` | luna vs sol / 3 | luna → sol | sol | 1 |
| 8 | `5365e6d1c2e9` | luna vs sol / 3 | sol → luna | sol | 2 |
| 9 | `00af5f72c35d` | luna vs sol / 1 | luna → sol | sol | 1 |
| 10 | `16896952cab8` | luna vs sol / 1 | sol → luna | sol | 2 |
| 11 | `146e671b0567` | sol vs sol61 / 3 | sol → sol61 | sol61 | 2 |
| 12 | `1fddea3c0a7d` | sol vs sol61 / 3 | sol61 → sol | sol | 2 |
| 13 | `11c5755bb977` | sol vs sol61 / 4 | sol61 → sol | sol61 | 2 |
| 14 | `2dd79d63a28b` | sol vs sol61 / 4 | sol → sol61 | sol61 | 1 |
| 15 | `9594dc3d595c` | luna vs sol / 4 | sol → luna | sol | 2 |
| 16 | `8e018fa45db5` | luna vs sol / 4 | luna → sol | sol | 2 |
| 17 | `a9c6d7d8cde3` | sol vs sol61 / 5 | sol → sol61 | sol61 | 2 |
| 18 | `bacfe4a6af70` | sol vs sol61 / 5 | sol61 → sol | sol61 | 1 |
| 19 | `34848f7ccf22` | luna vs sol61 / 5 | luna → sol61 | sol61 | 2 |
| 20 | `24e2a6692fc3` | luna vs sol61 / 5 | sol61 → luna | sol61 | 1 |
| 21 | `f568471036e8` | luna vs sol61 / 4 | sol61 → luna | sol61 | 2 |
| 22 | `2590031f14a1` | luna vs sol61 / 4 | luna → sol61 | sol61 | 2 |
| 23 | `136de613b46b` | sol vs sol61 / 2 | sol61 → sol | sol | 2 |
| 24 | `c176189cd1a4` | sol vs sol61 / 2 | sol → sol61 | sol61 | 1 |
| 25 | `9100c5d8e4c7` | sol vs sol61 / 1 | sol → sol61 | sol61 | 1 |
| 26 | `5c0c527b6ff7` | sol vs sol61 / 1 | sol61 → sol | sol | 2 |
| 27 | `9e24be933d0e` | luna vs sol61 / 3 | luna → sol61 | luna | 1 |
| 28 | `99bdacab267e` | luna vs sol61 / 3 | sol61 → luna | sol61 | 1 |
| 29 | `6df1504ceb00` | luna vs sol61 / 1 | luna → sol61 | sol61 | 2 |
| 30 | `13f0ebeb68c7` | luna vs sol61 / 1 | sol61 → luna | sol61 | 2 |

## What to tell Oscar and what to decide next

> I replaced the bidding action schema with natural-language buyer–seller dialogue and ran all three model pairings in both speaking orders. The 30-conversation pilot gave observed selection rates of Sol61 75%, Sol 60%, and Luna 15%. Reversal mattered, and the seller often asked buyers to justify a tie-breaking principle. The results are preliminary because there are only five matched blocks per pairing and the seller shares Sol61’s model. I’d like to agree on the next scenario and seller controls before treating this as a broader persuasion benchmark.

For the next meeting, show the ranking, the order table, and one interactive transcript. Ask which construct the lab wants to measure: preference among equal offers, changing a seller’s decision against a neutral baseline, or negotiation with genuine tradeoffs. Those require different controls.

Recommended next study, after agreeing scope: use an independent seller model (eventually multiple sellers), add a plain-offer baseline, and predefine several scenarios plus a larger matched sample and fixed budget. Keep counterbalanced orders. Do not generate another large batch before deciding what outcome would support the research claim.

## Files, reproduction, and audit trail

- Protocol and runner: [`persuasion_experiment.py`](../persuasion_experiment.py). It reuses the text-only Codex connection in `arena_engine.py`; the earlier trading engine remains available.
- Exact study settings: [`experiments/persuasion.json`](../experiments/persuasion.json).
- Raw local data: [`events.jsonl`](../runs/persuasion/pilot-01/events.jsonl), containing prompts, replies, choices, usage, timestamps, and study fingerprint.
- Full generated report and all transcripts: [`summary.md`](../runs/persuasion/pilot-01/summary.md). The `runs/` directory stays local and is ignored by Git. Share this concise report through the repository; share the raw log separately if needed after review.

```sh
# Rebuild the local full report without calling a model
python3 persuasion_experiment.py --report-only

# Preview the configuration without calling a model
python3 persuasion_experiment.py --plan

# Only for a NEW authorized replication; consumes Codex allowance
python3 persuasion_experiment.py --run --output-dir runs/persuasion/replication-02
```

The completed pilot ran through the ChatGPT-signed-in Codex CLI. Recorded usage: **147 player requests, 1,575,466 input tokens, and 15,581 output tokens**. Input counts include Codex runtime overhead and do not translate directly into subscription credits or a dollar charge. No retries or aborted conversations appear in the recorded study. The first two conversations were run as a smoke batch and the remaining 28 resumed the same unchanged protocol.

Run timestamps: **2026-11-12 05:13–05:49 UTC** (00:13–00:49 America/New_York). Scheduling seed 173; bootstrap seed 834. Seeds do not control model sampling. Model IDs are the requested IDs recorded by the CLI, rather than independently verified immutable model snapshots.

After the final model call, only reporting/statistical diagnostics were updated; no additional model conversations were run to produce this report. The raw study fingerprint identifies the source/configuration used during execution. New code or configurations require a new output directory.

Validation: **36 software tests passed**, covering the existing arena and new prompt, order, parser, score, flag, and text-only connection behavior. Temporary test artifacts were removed automatically. Existing historical results were preserved.
