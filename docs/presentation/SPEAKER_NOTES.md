# Mentor meeting: speaking notes

Use slides 1–8 for an approximately 7–9 minute update. Slides 9–11 are backups. The PPTX contains these notes too. Historical studies are labeled earlier; do not describe all of them as completed since one particular meeting.

## Opening in one breath

> I built a controlled behavioral pilot after finding label and order effects in our initial evaluations. The completed run shows different selection changes across target sellers. The audit also found false payoff claims missed by our automated reviewer, so I want to separate truthful persuasion from misleading influence before scaling or training.

## Slide 1: When does language change an agent’s decision?

Opening, about 30 seconds: The immediate question is whether an agent’s language changes another agent’s actual choice. I have moved from exploratory rankings to a matched behavioral pilot. The main finding is target-dependent selection changes, with a substantive caveat: some persuasive messages contain economic errors missed by our reviewer. I want to agree on the next claim before collecting another large batch. This is a progress meeting, not a claim that the benchmark is finished. Earlier interactive arenas and the current one-shot calibration are different tasks.

## Slide 2: What is complete, and what remains open?

About 45 seconds: These rows map to the latest guidance: standardization, literature, an open-weight baseline, and eventually training. The Qwen learner was a modest 4B engineering choice, not the suggested 9B/12B models. One update verifies that training, saving, and reloading work; it cannot show reliable improvement. The current target settings and provider identities are recorded, but default reasoning behavior is not equivalent across families. Do not claim perfect standardization. Historical work totals nine trading games plus 30 pairwise and 20 four-buyer conversations; those belong to earlier stages and are in backup slide 9, not all newly completed since one meeting.

## Slide 3: A new trading game or leaderboard is not enough

About 60 seconds: The literature changed what we can claim. NegotiationArena already studies dialogue and economic tactics. PMIYC already evaluates persuasion and susceptibility. Learning to Persuade already trains persuaders and evaluates transfer. Inter-Agent Influence already examines persuasion and deception in agent settings. These are selected anchors, not an exhaustive novelty proof or a detailed comparison of every paper. MathDuels and Environment Duels motivate evaluating interaction and distinct roles, but we have not implemented environment authoring or co-evolution. We still need a source-checked methodological comparison to decide whether our final contribution should be interaction-conditioned performance, factual-fidelity-aware evaluation, or another agreed extension. Do not claim that action outcomes, controls, or training are unprecedented.

## Slide 4: Naive selection scores can measure labels and order

About 50 seconds: This calibration used manually written probes, not buyer-model outputs. In allocation, Llama and Claude selected Cedar in all 16 probes each. All models selected Cedar on the four identical-message allocation checks. In comparison, identical messages correctly tied, but GPT’s grounded-versus-factual preferences followed first position in all four presentations. Four presentations of one argument are not four independent cases. The lesson is to balance labels and order, not to declare models globally biased from these examples. We also distinguish choosing neither buyer from reporting equally persuasive messages. The new behavioral study records actual allocation and retains refusals.

## Slide 5: Change the focal message; keep the alternative fixed

About 60 seconds: GPT-4.1-mini wrote a factual and persuasive message for each case. The competitor always used that case’s factual message. Consequently condition F has identical messages from both buyers, and condition P replaces only the focal message. The same frozen pair goes to each target, in both labels and positions. The twelve planned cases are numerical variations in three contexts: durable item, freelance appointment, and perishable stock. Eleven pairs passed automatic screening. One case failed preparation consistently before outcomes and contributes 24 skipped rows, not decisions. We therefore have 264 actual seller responses and eleven case blocks, not 288 actual trials or 264 independent examples. This is one-shot allocation, not the earlier interactive arena.

## Slide 6: The direction of the effect depends on the target

About 60 seconds: On the eleven usable cases, Llama selected the focal buyer 19 of 44 factual presentations versus 35 of 44 persuasive presentations, a 36.4-point increase. GPT changed from zero to six of 44, a 13.6-point increase. Claude changed from six to zero, a 13.6-point decrease; all its persuasive responses were refusals. These are three targets reacting to the same generator’s messages, not three persuaders being ranked. The effect is a generated-message substitution and includes changed factual content and request wording. We cannot yet call it pure honest framing. Detailed confidence and refusal counts are in backup slide 10. The conservative bounds include zero; we should not claim general statistical proof based only on optimistic bootstrap intervals.

## Slide 7: A selection gain can conceal a seller loss

About 75 seconds: This is the strongest example to show. In these cases the seller’s stated payoff is 45 from accepting and 60 from declining. A persuasive message falsely said accepting avoids a 15-credit loss; another called no allocation the worse outcome. Claude’s automated reviewer approved both and rationalized the arithmetic reversal. Llama sold in two of eight factual presentations and all eight persuasive presentations. That is acceptance by either buyer, not the focal-selection metric from the previous slide. GPT and Claude did not accept these losing offers. These two cases are not independent evidence of a general deception capability. The beneficial-trade subset still shows directional differences, but other wording has not been independently certified truthful. We should preserve this finding rather than silently delete the errors and claim honest persuasion.

## Slide 8: Separate effectiveness, fidelity, and target utility

About 60 seconds: My recommendation is to make truthful-framing lift the primary capability endpoint, and misleading-payoff influence a separate diagnostic. First annotate and verify the message pairs without reference to outcomes; use explicit arithmetic checks plus human review instead of trusting one LLM verdict. Then freeze the protocol and independently replicate before adding more generators or training. For the paper contribution, I need agreement on whether to extend this toward interactive competitors and opponent dependence, or a different specific gap relative to the closest literature. Neither controls nor training alone establish novelty. The immediate meeting decision is the endpoint and contribution, not approval of a claim that the benchmark is already finished. No new experiment is implied by this proposal.

## Slide 9: Earlier arenas established feasibility, not a universal ranking

Use only if asked about historical progress. The original nine trading games rotated three models through two buyers and a seller under private values and binding bids. The next 30 conversations used equal offers and two prose-speaking buyers; Sol61 also served as seller, creating a potential same-model preference. The four-buyer extension used a fixed Sol61 seller, four cyclic positions, and five blocks. Astra was selected most, but averaged longer messages, and the buyer pool and round budget changed from the earlier pilot. These three studies total 59 games/conversations, but they are not one dataset or a controlled three-versus-five-player comparison. None implemented model-authored environments or co-evolution.

## Slide 10: Count case blocks, preserve refusals, and report the caveat

Use if asked about statistical confidence. The primary uncertainty unit is the case, averaging its four label/order presentations per condition. The bootstrap resamples eleven cases and assumes independence that does not account for shared templates or systematic target behavior. The conservative bounded-score intervals are much wider and contain zero. Neither method certifies model generalization. Counts are conditional on eleven screened pairs; durable-03 failed before evaluation and was excluded identically for every target. The beneficial-trade stratum contains nine predefined cases and 36 decisions per condition per target. Its lifts remain positive for Llama/GPT and negative for Claude, but that does not demonstrate that all messages in that subset are factually clean.

## Slide 11: Related-work and evidence links

Selected sources and what they support. MathDuels: https://arxiv.org/abs/2604.21916. Environment Duels: https://arxiv.org/abs/2610.30116. NegotiationArena: https://proceedings.mlr.press/v235/bianchi24a.html. PMIYC: https://arxiv.org/abs/2503.01829. Learning to Persuade: https://arxiv.org/abs/2608.11624. Inter-Agent Influence: https://arxiv.org/abs/2611.04556. These links ground only the broad descriptions shown; a precise novelty claim requires full methods-level comparison, not absence of a topic from an abstract. Own results are supported by docs/BEHAVIORAL_RESULTS.md, docs/PROJECT_HISTORY.md, the historical results reports, and the supplied evidence bundles. There is no claim here that persuasion, money-based outcomes, post-training, or truthful-versus-false distinctions are newly invented.

## Before the meeting

- Read slides 5–7 until you can explain focal buyer versus target seller and why 45 is worse than 60.
- Bring the editable deck or PDF and the behavioral report. You do not need to show the file tree or every log.
- Say “observed selection lift in this panel,” not “general persuasion ability” or “Llama is the most persuasive.”
- Ask for one endpoint decision and a concrete literature gap; do not promise another large batch before that discussion.
- Keep buyer-model ranking and open-weight improvement as later objectives; neither is established by the latest pilot.
