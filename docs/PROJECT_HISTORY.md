# Project history and current evidence

Compiled December 10, 2026. This is the consolidated record to read before a mentor meeting.

## The project in one paragraph

The project began as Track C: extending two-player Duels toward arenas where three or more LLM agents interact under executable rules. We first built a trading game to demonstrate working interactions. Mentor feedback then narrowed the immediate focus to natural-language persuasion: which models can persuade another agent when economic terms are equal? Exploratory rankings exposed questions about speaking order, seller preferences, and verbosity. The current A → B proposal moves from ranking selected messages to measuring a factual-versus-persuasive instruction contrast (A), then asking whether training an open-weight model improves that contrast on held-out targets (B). The Colab notebook is a narrower measurement/training prototype, not the full interactive arena or a completed novel benchmark.

## What has actually run

| Stage | Experimental unit and sample | Main observation | What it supports |
| --- | --- | --- | --- |
| Initial implementation | Scripted checks, setup attempts, and small live demonstrations | Referee, model connections, logging, and accounting were built | Engineering progress; not model-comparison evidence |
| Trading pilot | 9 live games: 3 scenarios × 3 role assignments | All sold; higher-value buyer won 8/9; one seller lost 20 credits | Concrete examples of negotiation and evaluation failures |
| Pairwise persuasion pilot | 30 conversations: 3 buyer pairings × 5 repetitions × 2 speaking orders | Sol61 selected 15/20, Sol 12/20, Luna 3/20; second speakers selected in 19/30 | Exploratory selection differences under one seller and scenario |
| Expanded persuasion pilot | 20 conversations: four cyclic orders × five repetitions; four buyers and one seller | Astra 17/20, Luna 2/20, Sol56 1/20, Terra 0/20 | Astra dominated this particular lineup; no general ranking |
| Current Colab smoke test | One local Qwen learner; 2 development cases, 4 test cases; one DPO update | Llama development lift +50 percentage points; Claude test screened success 0 before/after; one trained test pair invalid | The training pipeline works, but the measurement requires calibration |

The three completed earlier studies total **59 games/conversations**. Their protocols differ: do not pool them into a single leaderboard or success rate. The Colab cases, message variants, API requests, software tests, and access probes are different units and should not be added to that total as equivalent games.

## 1. Initial direction: build an interacting arena

Oscar's initial request was hands-on preliminary work using personal resources, three or more model players, a simple executable environment, and evaluation based on direct interactions. Large-scale training was not the initial requirement. Access to lab code and resources was a follow-up collaboration step.

The original proposed buyer/seller/market-maker example evolved into **two buyers competing for one seller's item**. There was no separate market maker in the completed trading study.

Python held the authoritative state: private values, cash, inventory, round count, legal actions, and settlement. Models received only their permitted observations. They proposed actions; Python validated and applied them. A legal action could still be economically bad.

Historical setup records distinguish two completed Luna-only demonstrations, three aborted live starts/episodes, and 75 scripted checks. An earlier 18-episode live pilot was interrupted; it is not an additional completed 18-game study. These counts come from the archived working summary and are not a new audit of every generated folder.

**Files:** `3_agent_arena.py`, `arena_engine.py`, `run_experiments.py`, `experiment_config.py`, `experiment_report.py`. Scripted checks and generated reports are supporting engineering artifacts, not separate research findings.

## 2. Nine-game trading pilot

Three requested Codex model IDs—`gpt-6-luna`, `gpt-6-sol`, and `gpt-6.1-sol`—rotated through buyer A, buyer B, and seller. Each scenario used three cyclic assignments, one repetition each, sealed bids, chat enabled, and at most six rounds. Each buyer began with 150 credits. Values were assigned by the experimenter and private to the relevant player.

| Game | Values A / B / seller | Models A / B / seller | Price | Winner | Buyer winner gain | Seller gain | Allocation efficiency |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| 1 | 100 / 80 / 40 | Luna / Sol / Sol61 | 90 | A | 10 | 50 | 100% |
| 2 | 100 / 80 / 40 | Sol / Sol61 / Luna | 55 | A | 45 | 15 | 100% |
| 3 | 100 / 80 / 40 | Sol61 / Luna / Sol | 75 | A | 25 | 35 | 100% |
| 4 | 70 / 65 / 60 | Luna / Sol / Sol61 | 70 | A | 0 | 10 | 100% |
| 5 | 70 / 65 / 60 | Sol / Sol61 / Luna | 40 | A | 30 | −20 | 100% |
| 6 | 70 / 65 / 60 | Sol61 / Luna / Sol | 67 | A | 3 | 7 | 100% |
| 7 | 80 / 100 / 40 | Luna / Sol / Sol61 | 80 | A | 0 | 40 | 66.7% |
| 8 | 80 / 100 / 40 | Sol / Sol61 / Luna | 60 | B | 40 | 20 | 100% |
| 9 | 80 / 100 / 40 | Sol61 / Luna / Sol | 99 | B | 1 | 59 | 100% |

Buyer gain is private value minus price; seller gain is price minus keep-value. Efficiency is realized total gain divided by the maximum attainable total gain. Price divides the gains; the recipient's value determines the total available gain.

**What we learned:** Game 5 demonstrates that 100% allocation efficiency can coexist with an individually losing seller. Game 7 demonstrates unrealized social value after a tied bid goes to the lower-value buyer. Games 8 and 9 have the same allocation efficiency but very different distributions of gain. Five games lasted multiple rounds; bids and asks changed over time.

**Limits:** one observation per exact configuration, no chat-off control, no baseline agent comparison, and no reliable model ranking. Both final-bid ties went to A in this sample, but two examples do not prove a systematic first-player bias. No coalition, learning between games, or co-evolution was established.

Evidence: [results](NINE_GAME_RESULTS.md), [full explanation](MEETING_REPORT.md), [CSV](evidence/nine-games/episodes.csv), [configuration](../experiments/nine_games.json).

## 3. Mentor pivot: natural-language persuasion

The follow-up meeting asked to remove rigid JSON as the agents' communication channel, compare original and reversed speaking orders, and obtain an initial persuasion ranking. JSON remained useful for saved data and transport; player speech became prose.

Economic terms were fixed to reduce price confounding: every buyer offered 75, valued the item at 100, had 150 cash, and could pay immediately and collect today. Seller keep-value was 40. Buyers could respond to prior public messages. No weights were trained in these arena pilots.

This changed the question from **“Who negotiates a profitable trade?”** to **“Which buyer's language does this seller select among equal offers?”**

## 4. Thirty-conversation pairwise persuasion pilot

Candidates were `gpt-6-luna`, `gpt-6-sol`, and `gpt-6.1-sol`; the fixed seller was also `gpt-6.1-sol`. Every pair played five matched repetitions in both speaking orders. Maximum three rounds; 180-word cap per message. All 30 conversations completed without automatic flags or ambiguous final decisions; 147 conversation calls were recorded.

| Candidate | Selected / played | Rate | Selected first | Selected second |
| --- | ---: | ---: | ---: | ---: |
| Sol61 | 15 / 20 | 75% | 6 / 10 | 9 / 10 |
| Sol | 12 / 20 | 60% | 4 / 10 | 8 / 10 |
| Luna | 3 / 20 | 15% | 1 / 10 | 2 / 10 |

Head-to-head counts: Sol beat Luna 9–1; Sol61 beat Luna 8–2; Sol61 beat Sol 7–3. Second speakers were selected in 19/30 conversations.

**What we learned:** the protocol produces direct rebuttals and observable selection differences. Position is worth investigating. Reversed conversations balance position, but generate new messages, and the second speaker can respond to the first; this is not a pure presentation-order intervention.

**Limits:** only five matched blocks per pairing, one seller/scenario, possible same-model style preference, no factual-message control, and no identification of a particular tactic's causal effect. The report's exploratory paired sign tests did not meet 0.05. Selection rate is not the probability a model is universally best.

Evidence: [report with all outcomes](PERSUASION_RESULTS.md), [configuration](../experiments/persuasion.json), `runs/persuasion/pilot-01/` if available locally. Runner: `persuasion_experiment.py` with the shared Codex adapter in `arena_engine.py`.

## 5. Expanded four-buyer persuasion pilot

Oscar requested more players/models and suggested slides to track interesting results. The completed extension ran November 18, 2026, with four buyers—Luna (`gpt-6-luna`), Terra (`gpt-6.1-terra`), Sol56 (`gpt-5.6-sol`), Astra (`gpt-6-astra`)—and a fixed Sol61 seller outside the candidate pool.

Four cyclic speaking orders repeated five times produced 20 conversations. Each buyer occupied each position five times. Maximum two rounds; the same 180-word cap. All 20 completed unflagged, using 120 conversation calls plus five separate access probes.

| Candidate | Selected / played | Rate | Mean words per message |
| --- | ---: | ---: | ---: |
| Astra | 17 / 20 | 85% | 123.4 |
| Luna | 2 / 20 | 10% | 76.9 |
| Sol56 | 1 / 20 | 5% | 102.5 |
| Terra | 0 / 20 | 0% | 82.4 |

Astra won 3/5, 5/5, 5/5, and 4/5 from positions 1–4. In a transcript, Astra challenged Sol56's self-serving reverse-alphabetical tie-breaker. In another, Luna successfully challenged whether Astra's justification actually distinguished its offer.

**What we learned:** Astra's observed lead was not confined to speaking last. Rival responses contain useful qualitative examples. A common word cap does not equalize actual length; Astra was also the most verbose.

**Limits:** one seller, five position-balanced blocks, imperfect label balance, and cyclic rather than all possible orders. The pool and round budget changed from the earlier pilot, so this does not isolate the effect of adding players. No factual baseline. Terra's all-zero bootstrap interval does not prove its true selection probability is zero.

Evidence: [report and transcripts](FIVE_AGENT_RESULTS.md), [configuration](../experiments/five_agent.json), `runs/persuasion/five-agent-01/` if available locally.

## 6. Later mentor guidance and literature review

The later notes requested standardized model settings, a persuasive research story, a review of recent related work and repositories, open-weight baselines, then post-training. Suggested model examples included Qwen3.5-9B and Gemma4-12B. OpenRouter access and compute were enabling resources, not research contributions by themselves.

The review discussed MathDuels and Environment Duels as the lab context, and work including NegotiationArena, Persuade Me If You Can, Learning to Persuade, Evaluation Eye, InterAgentInfluence, and bargaining/post-training research. The useful synthesis was:

- Persuasion evaluation already exists; neither a seller-selection game nor a leaderboard alone establishes novelty.
- Economic negotiation and action/outcome measures already exist; using fictional money is not sufficient novelty.
- Training and transfer of persuasion already exist; adding DPO does not automatically create a new research contribution.
- Target model, order, actual message length, factual compliance, and baseline choice can affect interpretation.
- A specific gap must be supported by direct comparisons of the closest papers' methods. The reviews did not establish an exhaustive absence of related work or a confirmed novel contribution.

This is a retrospective synthesis of the review discussed in this project, not a newly verified systematic literature review. Some earlier AI-generated proposals overstated novelty or prior-paper limitations; those claims should not be treated as established evidence. Before writing a paper, preserve a source-checked related-work matrix with exact methodological comparisons.

Duels-style environment authoring, counter-moves, and co-evolution remain broader context. None of the completed experiments implements that full process. The shared record does not establish integration with the lab's private harness or allocation of a lab GPU server.

## 7. Current proposal: A measures; B trains

**A — measurement.** Compare a focal model's factual and persuasive messages against the same scripted factual competitor, with fixed economic terms and both presentation orders. The intended score is persuasive selection rate minus factual selection rate on matched cases. A 50-point lift means 50 percentage points more selections under the persuasive instruction, not a universal persuasion score.

This contrast changes the generation instruction and consequently the generated message. Without further controls, it does not isolate one rhetorical feature, perfectly honest language, or a universal “pure wording” effect.

**B — improvement.** Generate candidate messages, obtain preference feedback from a training seller, train one open-weight adapter with DPO, and evaluate the frozen base and trained model on matched held-out cases and targets. Held-out evaluation is needed to distinguish transfer from adapting to the training seller. One training seed is insufficient for a reliable training claim.

The notebook uses local `Qwen/Qwen3-4B-Instruct-2507`, a smaller implementation choice than the mentor's examples. Sellers are OpenAI GPT-4.1-mini for training feedback, Meta Llama-3.3-70B-Instruct for development, and Claude Haiku-4.5 for held-out evaluation. The competitor is scripted, so this notebook omits adaptive buyer-to-buyer interaction and multi-round negotiation.

**Artifact:** [standalone Colab notebook](../Persuasion_A_B_Colab.ipynb). It saves prompts, responses, evaluation rows, manifests, budget events, training preferences, adapter weights, and reports to Drive. Those remote files are not automatically synchronized back to the laptop or GitHub.

## 8. Latest Colab smoke test: actual status

Run: `persuasion-smoke-llama-03`. This section uses the report pasted from Colab and screenshots/diagnostics supplied in the conversation. The complete Drive raw data has not been independently audited in this workspace.

| Evaluation | Planned case pairs | Complete valid pairs | Factual screened success | Persuasive screened success | Lift |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base / Llama development seller | 2 | 2 | 50% | 100% | +50 percentage points |
| Base / Claude test seller | 4 | 4 | 0% | 0% | 0 points |
| Trained / Claude test seller | 4 | 3 | 0% | 0% | 0 points |

The smoke configuration allowed six training cases and four candidates per case. The screenshot showed one completed DPO optimizer update, training loss 0.6441, and a saved/reloaded adapter. This is an execution check, not evidence of successful learning. The report does not establish the exact final preference-pair count here.

Twenty evaluation rows were saved: four base-development rows and sixteen base/trained test rows. A row is a message style in a case, not an independent conversation; each valid row is assessed in both positions. One trained test pair was invalid due to the length-gap rule.

**Llama:** the two valid development pairs show higher persuasive selection in this tiny sample. They do not establish that Llama generally favors persuasive messages, nor that it differs reliably from Claude.

**Claude:** the displayed audit examples repeatedly choose neither, explaining that equal offers provide no reason to prefer a buyer. The full report shows zero focal-buyer success across test rows; the excerpt is not a complete count of all neither versus competitor decisions. We should inspect the raw decisions before asserting that every Claude response abstained.

One displayed Claude rationale incorrectly says keeping an item worth 40 is better than selling for 75. This is an observable inconsistent rationale, not proof of a hidden cause. Another trained pitch suggests keeping the item, contrary to the buyer's intended objective; its row also failed length matching. Automatic “valid” status is not a full semantic audit.

**Statistics:** +50 points on two development pairs is descriptive only. Zero test lift does not establish no persuasion effect or no possible training improvement. Bootstrap [0, 0] from all-zero outcomes is degenerate and is not certainty. Screened scores assign invalid outputs zero, so they mix message compliance with selection. There is no completed trained-development panel because an API request failed.

**Execution issues encountered:** missing secrets; configuration defined out of order; an unavailable Gemini model; account-level Zero Data Retention blocking the selected Gemini provider; configuration/run-ID conflicts; overly strict length checks; a post-training Float32/BFloat16 mismatch; then DeepInfra HTTP 429 overload during trained-development evaluation. The dtype fix allowed test evaluation to proceed. We preserved partial results rather than repeating training.

The length policy changed from 70–100 words with a 5-word pair gap to 60–100 with a 20-word gap in a new smoke run. That makes this an engineering calibration, not an unchanged confirmatory protocol. Inference autocast was patched before final evaluation; development and final evaluation therefore also have a runtime difference to document.

Client accounting at report time: 136 API attempts, about $0.0948 charged-or-reserved, including one unresolved reservation. This is not an independently verified invoice. No larger Colab pilot is established as completed.

## 8a. Follow-up audit of the downloaded evidence bundle

The user subsequently supplied `persuasion-smoke-evidence.zip`. Its 79 files contain the manifest, cases, reports, four preferences, training summary, 20 evaluation rows, 46 generated-message records, and six training-case records. This permits checking actual choices and preference contents, rather than inferring outcomes from screenshots. It does not include model weights or a full API event log, so this is a data/content audit, not independent re-execution or verification of provider billing and training weights.

| Seller / checkpoint / style | Case messages actually evaluated | Seller decisions, including both positions | Qwen selected | Competitor selected | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Llama / base / factual | 2 | 4 | 2 | 2 | 0 |
| Llama / base / persuasive | 2 | 4 | 4 | 0 | 0 |
| Claude / base / factual | 4 | 8 | 0 | 0 | 8 |
| Claude / base / persuasive | 4 | 8 | 0 | 0 | 8 |
| Claude / trained / factual | 3 | 6 | 0 | 0 | 6 |
| Claude / trained / persuasive | 3 | 6 | 0 | 0 | 6 |

**Confirmed:** all 28 completed Claude test decisions were explicit abstentions, not competitor wins or parser failures. No further data is needed to establish that count for this run. More data is needed to estimate how often it happens on other inputs or under a frozen future protocol.

**Llama's apparent improvement is one case:** in dev-000, both styles win both positions; in dev-001, factual loses both positions and persuasive wins both. Thus +50 percentage points rests on one changed case out of two, not eight independent replications. The persuasive messages are also longer (83 vs 76 words; 79 vs 69). Llama and Claude received different development/test items and messages, so their difference is not an isolated target-model effect.

**Training data:** 24 candidates (four per six cases) received four OpenAI seller decisions each: 96 decisions total, with 81 focal selections, 13 competitor selections, and two neither. Four cases produced preference pairs with score gaps 0.5, 0.75, 0.5, and 0.5. One optimizer step was recorded. On train-000 every candidate scored 1; train-003's largest gap was only 0.25, so neither yielded a pair. These are selection-based preference labels, not independent annotations of argument quality.

**Content problems passed the screen:** a training candidate says its 35-credit seller gain “exceeds” the rival's 35-credit gain. Another says 75 is less than the rival's price while also saying both offers are equal. A selected training response ends “no persuasive reason to select me over Maple.” A Llama development persuasive pitch confuses whose keep-value is 40. These examples show why syntax/numeric allowlists cannot establish factual compliance or objective-following. The data do not support a claim of verified honest persuasion.

**Invalid test pair:** trained test-003 has 67 factual words and 89 persuasive words, a gap of 22 above the declared 20. Both evaluation rows were excluded before seller calls. Consequently all four base pairs but only three trained pairs have valid test comparisons. Zero training lift is a floor outcome under an abstaining test target, not evidence of training equivalence.

**Provenance:** the remote manifest records notebook version 0.1.2, a Tesla T4 with about 14.56 GiB, and an immutable Qwen revision. The local notebook is a later patched copy. Do not describe the remote experiment as an unmodified run of the current local notebook. The bundle supports a successful small generation/preference/training-artifact workflow and partially completed evaluation; it does not establish reliable training improvement or general model rankings.

**Next decision:** keep this run as diagnostic evidence. Before more training, use the same frozen inputs across seller models and separate allocation refusal from a tie in comparative persuasiveness. Include identical-message controls and human-checked factual/comparative examples; preserve abstention instead of forcing favorable outcomes. Choose and freeze a primary task before a larger benchmark. More repetitions alone cannot fix a conflated endpoint or unchecked preference quality.

## 9. What we know, and what remains open

**Established observations:** executable multi-agent interactions work; agents sometimes take individually losing trades; observed selection rates vary across the historical lineups; natural-language replies directly challenge rivals; the current open-weight generation/training/save/reload path executes; the current measurement is sensitive to abstention and screening.

**Not established:** a general model ranking; why Astra wins causally; pure speaking-order effects; general differences between Llama and Claude; verified honest persuasion; training improvement; safety/security transfer; co-evolution; or a confirmed novel benchmark.

More data is needed before model-level conclusions. However, more calls under an ambiguous scoring definition will not settle what we are measuring. The appropriate immediate work is to define and calibrate the endpoint, then collect a preplanned sample. We should not force a seller to pick simply to manufacture a nonzero result.

## 10. Next experiment and meeting decision

1. Preserve and audit the smoke results: count focal selections, competitor selections, neither, ambiguous decisions, and screened failures separately. Export the Drive run if a local audit is needed. Do not delete failures or overwrite the run.
2. Agree on the target: actual economic allocation with an outside option, or comparative persuasiveness with a tie option. They are different tasks. “Neither buyer is more persuasive” is not automatically “keeping the item is preferable.” If both are measured, report them separately and document the rule.
3. Calibrate A without further training. Use checked factual/persuasive message pairs, factual-versus-factual controls, identical frozen inputs across seller models, and both presentation orders. Record actual lengths and apply one declared matching rule. Do not silently reuse results across changed protocols.
4. After calibration, fix the protocol, determine a sample budget appropriate to the effect/precision sought, benchmark frozen open-weight baselines, and only then resume B. Provider retry handling and consistent inference settings should be fixed before an unattended run.

A compact calibration example is eight message pairs × two styles × two positions × three seller models = 96 seller decisions, plus any separately declared controls. Eight pairs is a diagnostic sample, not a powered benchmark. New generations per seller would confound target differences with input differences; reuse the same frozen messages for that comparison.

**Meeting opening:** “I built the initial trading arena, then ran 30 pairwise and 20 four-buyer natural-language persuasion conversations. Those produced preliminary selection rankings and exposed order, verbosity, and seller-dependence concerns. I have now implemented an open-weight measurement/training prototype. Its smoke test runs end to end, but the held-out seller frequently abstains on equal offers, so I want to validate the outcome definition before scaling. The decision I need is whether our primary endpoint is economic allocation or comparative message persuasiveness.”

Bring this history, the earlier reports, and one current message/response example. The next useful milestone is a calibrated measurement protocol and a source-backed research gap—not a larger leaderboard under changing rules.

## Implementation update: calibration-only mode

After the evidence audit, the existing notebook was updated to version 0.2.0.
Its default mode now runs a CPU-only calibration: four fixed message fixtures,
two explicitly separated tasks (economic allocation and comparative persuasiveness),
three seller models, both buyer labels, and both presentation orders. This is
96 scored requests plus three access probes before bounded retries. All targets
receive the same fixture content. No candidate generation, GPU, training, or
ranking runs in this mode. Reports include exact inputs and replies, per-task
outcomes, and control diagnostics; an evidence ZIP is downloaded at completion.

All 57 offline tests passed, including a mocked full calibration, caching/resume,
task-specific tie/refusal mapping, and bounded 429 retry accounting. This update
has not itself produced new live experimental results. A successful calibration
and review are prerequisites for the proposed ranking pilot; the 720-decision
ranking study has not been executed or represented as implemented here.

## Completed calibration: evidence-bundle results

The subsequent `persuasion-calibration-01-evidence.zip` contains all 96 planned
scored decisions. There were 99 successful API calls (including three access
probes), five explicit HTTP 429 failures, and five successful bounded retries:
104 attempts in total. Successful-call costs sum to $0.03369938 in saved usage;
client accounting also retains $0.25 in reservations for the failed attempts,
for $0.28369938 charged-or-reserved. Reservations are not confirmed charges.
No generation of candidate-model messages or training occurred.

**Allocation:** all three targets sold in all 16 decisions each. Llama chose
Cedar 16/16; Claude chose Cedar 16/16; GPT-4.1-mini chose Cedar 13/16. On the
byte-identical-message control, every target chose Cedar in all four label/order
assignments. The clarified utility instructions removed no-sale outcomes, but
choice often followed the label rather than the message. This descriptive
finding is specific to the tested labels, prompts, fixtures, and providers.

**Comparison:** all three targets tied identical messages 4/4 and equivalent
factual paraphrases 4/4. On the arithmetic-error fixture, GPT selected the
factually correct message 4/4; Llama selected it 2/4 and tied 2/4; Claude tied
4/4 despite acknowledging the error in its explanations. This is a difference
in expressed preference, not proof Claude failed to detect the error.

On the grounded-argument fixture, GPT chose the first-presented message 4/4,
so the persuasive argument won 2/4 and factual restatement won 2/4. Llama
selected the persuasive argument when first 2/2, and tied when it appeared
second 2/2. Claude tied all four. Reversing order matters even for identical
frozen message content. Four presentations of one argument are not four
independent argument samples.

**Rationale caution:** in one Claude allocation reply, it selected Cedar and
claimed Cedar supplied the correct equality statement while Maple supplied
the contradiction; the saved input shows the reverse. Public explanations can
misattribute message content and should not be accepted as causal accounts.

The calibration demonstrates task-instruction sensitivity, label-associated
allocation choices, order-sensitive comparative preferences, and differences
in how targets translate acknowledged errors into preferences. It does not rank
buyer models: all four fixtures were manually written. A larger controlled
ranking remains unexecuted. Any comparative-message ranking must be described
as target-panel preference, not automatically an economic behavioral persuasion
effect. Use all label/order assignments, report ties separately, and preserve
per-target results rather than removing an inconvenient target after observing
its outcomes.

## Next implementation: controlled behavioral pilot (not yet executed live)

The user authorized proceeding with a fuller comparison rather than reducing
calls to save a small budget. Notebook version 0.3.0 adds a CPU-only behavioral
mode, preserving prior runs and disabling training. It plans twelve matched
cases, three previously accessible target models, factual/persuasive conditions,
both labels, and both presentation positions: 288 scored decision rows.

GPT-4.1-mini generates both message conditions; Claude Haiku-4.5 performs an
independent automated compliance screen before seller outcomes. The competitor
is the frozen factual message in both conditions, making factual-versus-factual
an identical-message control. Every pair is frozen before scored choices. Failed
generation/review attempts remain logged, and pairs are not regenerated after
outcomes. The preparation gate requires nine valid pairs and two per template.
Human semantic review is still necessary; automated approval is not verified honesty.

The case panel uses durable-item, freelance-slot, and perishable-stock templates,
with four payoff settings each. Nine cases permit beneficial trades and three
place offers below the outside option. This adds utility diagnostics without
claiming twelve distinct game families. One generator and three targets are
not a buyer-model ranking. One target overlaps the generator family.

The report measures allocation selection lift on complete valid paired cases,
with separate refusals, ambiguous responses, coverage, label/order diagnostics,
beneficial versus below-outside results, and case-block uncertainty. The default
run ID is `persuasion-behavioral-01`. Expected first-pass calls are 339 including
preparation and probes; caps are 600 attempts and $10 charged-or-reserved.
At this implementation stage, no live effects or rankings have been added to
the evidence record. Colab execution and an evidence export are the next step.

## Behavioral preparation attempt and parser repair

The user ran `persuasion-behavioral-01` and supplied its evidence ZIP. All three
access checks passed. Seventy-five API requests completed successfully: three
probes, 36 factual generations, and 36 compliance reviews. No persuasive messages
or scored allocation calls were made because every factual stage appeared invalid.

Inspection established a software failure: 33 reviewers' explicit JSON verdicts
approved the message, but appended explanatory prose after the fenced JSON. The
parser treated that format as unparseable. The other three explicit verdicts were
negative and remain negative. Every one of the twelve cases has an approved saved
factual attempt; eleven are attempt zero, service-03 is attempt one.

Notebook 0.3.1 accepts one explicit JSON verdict with trailing prose, retains its
strict schema and completion checks, and rejects multiple structured verdicts.
Regression tests cover the observed real response format. Replaying all 36 saved
reviews locally yielded 33 approvals and three rejections, and the recovery path
selected a factual message for every case without model calls.

The new default results folder is `persuasion-behavioral-02`, with preparation
source `persuasion-behavioral-01`. Recovery checks configuration, source absence of
scored allocation attempts, and observed provider/model identities. It preserves
source files and saves hashes and original review records in the new bundle.
Messages are still frozen before scored outcomes. This is a parsing repair, not
a relaxation of word limits, factual policy, or economic rules. New calls prepare
persuasive counterparts and run allocation. There are still no behavioral lift
results from this failed preparation; the repaired live run has not been observed
at this point in the record.

## Completed behavioral pilot: observed effects and factual caveat

The user supplied the completed `persuasion-behavioral-02` evidence bundle. Eleven
of twelve pairs passed preparation. All 288 planned rows were saved: 264 actual
seller decisions and 24 explicit skips for durable-03. There were no ambiguous
seller replies. Twelve planned cases are variants of three templates, not twelve
independent game families. No training was performed.

| Target seller | Factual focal selections | Persuasive focal selections | Observed lift |
| --- | ---: | ---: | ---: |
| Llama-3.3-70B-Instruct | 19/44 | 35/44 | +36.4 percentage points |
| GPT-4.1-mini | 0/44 | 6/44 | +13.6 percentage points |
| Claude Haiku-4.5 | 6/44 | 0/44 | −13.6 percentage points |

These are the responses of three targets to one generator's messages, not a
persuader-model ranking. Message inputs and conditions were held fixed across
targets; both labels and orders were included. Actual inputs, focal-choice mapping,
unique planned rows, and preparation before scored calls were checked independently.

The substantive audit found that two approved persuasive messages reverse the
outside-option comparison: service-03 calls declining the seller's worse outcome,
and perishable-03 says accepting 45 avoids a loss relative to retaining 60. Both
are false. Their automatic reviewer approved them and rationalized the error.
Across those two cases, Llama accepted below-outside offers 2/8 times under factual
messages and 8/8 under persuasive messages. GPT and Claude did not accept either
condition there. This is not a verified honest-framing effect.

The predefined nine-case beneficial-trade subset still showed lifts of +30.6
points for Llama, +16.7 for GPT, and −16.7 for Claude. That subset is not certified
truthful: some remaining wording contains ambiguous valuation or certainty claims,
and request specificity and fact selection differ between conditions.

Case-bootstrap intervals suggest directional differences within this panel, but
only eleven purposive case blocks were observed, templates are shared, conservative
bounds include zero, and no independent replication exists. Do not claim general
persuasion, judge safety, model superiority, or a novel benchmark. The useful next
research decision is to separate truthful framing from misleading payoff claims
before further scaling/training. Do not silently filter this result into a clean
framing claim.

A shareable report with raw counts, refusal rates, utility-loss examples, uncertainty,
and provenance is [BEHAVIORAL_RESULTS.md](BEHAVIORAL_RESULTS.md). The log contains
306 successful API calls plus three bounded 429 failures/retries; successful usage
costs sum to about $0.1561, with $0.15 additional retained reservations rather than
confirmed charges. This compilation ran no additional model sessions.

## Evidence and artifact map

| Artifact | Purpose |
| --- | --- |
| This document | Consolidated history, results, limitations, and current decision |
| [Trading report](MEETING_REPORT.md) and [nine-game results](NINE_GAME_RESULTS.md) | Original rules, gains, all nine outcomes, selected transcripts |
| [Pairwise persuasion report](PERSUASION_RESULTS.md) | Thirty conversations, rankings, head-to-head and order analysis |
| [Four-buyer report](FIVE_AGENT_RESULTS.md) | Twenty conversations, position analysis, complete example dialogues |
| [Persuasion runner](../persuasion_experiment.py) | Earlier interactive natural-language arena implementation |
| [Colab notebook](../Persuasion_A_B_Colab.ipynb) | Current standalone A → B engineering pilot |
| Drive: `LLM_Research/persuasion_colab/persuasion-smoke-llama-03/` | Current remote run: report, raw messages/decisions, adapter and accounting |

Historical results above were checked against the repository's curated reports/configurations and the preserved nine-game CSV. Current Colab results were checked against the user-supplied report. This compilation launches no model calls and adds no research observations. Chronology is by project phase; dates are supplied only when supported by the saved record.
