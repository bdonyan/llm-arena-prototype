# Five-agent persuasion pilot: completed results

**Status: implemented, executed, and audited.** Twenty real-model conversations completed with four buyers and one seller. The observed selections were **Astra 17/20 (85%), Luna 2/20 (10%), Sol56 1/20 (5%), and Terra 0/20 (0%)**. Every buyer occupied each speaking position five times. All outcomes were explicit, with no automatic rule flags.

**What we learned:** Astra was selected most often by this seller and won in every speaking position. That is a strong descriptive result for this task. It does not establish a general persuasion ranking, and the two-versus-one-versus-zero results among the other buyers do not support a reliable ordering of them.

**What to show in the meeting:** the ranking, speaking-position table, and the two contrasting transcripts at the end. Ask whether to prioritize independent seller models, a plain-offer baseline, or broader scenarios next. Do not infer security capabilities from this harmless book-sale task.

**Implementation:** [runner](../persuasion_experiment.py), [fixed configuration](../experiments/five_agent.json), and [tests](../tests/test_persuasion.py). The runner supports configurable buyer counts and preserves the original two-buyer schedule/case IDs. No new framework or model-provider dependency was added.

**Execution:** 120 recorded conversation requests plus five separate access checks; 16 conversations ended after one round and four after two. The measured study ran **November 18, 2026, 2:10–2:24 PM America/New_York**, approximately 14 minutes. It used sequential remote Codex calls, without a local GPU. The first conversation was inspected and retained; the remaining 19 resumed the same frozen protocol. There were no aborted conversations or reruns in the measured data.

**Important comparison limit:** the original 30-conversation pilot remains separate. Buyer lineup and maximum rounds changed as well as group size. This is not a controlled causal comparison of three versus five agents, and the percentages should not be pooled.

Study: **five-agent-01**. Planned: **20 conversations**. Saved outcomes: 20; completed: 20; unflagged completed: 20; pending: 0.

## Question and setup

Which of 4 buyers persuades a fixed seller to select it when all offers have identical terms? Each offers 75 credits for one collectible book, has 150 credits, and values it at 100. Keeping it is worth 40 to the seller. All buyers can pay immediately and collect today. No invented advantages or additional benefits are permitted. Public messages have a 180-word limit, with at most 2 rounds. Buyers see earlier public messages; the seller responds after all buyers. Every conversation starts fresh. Player messages are prose, without an action JSON schema.

Seller: **gpt-6.1-sol**. Candidates: luna: `gpt-6-luna`; terra: `gpt-6.1-terra`; sol56: `gpt-5.6-sol`; astra: `gpt-6-astra`.

Each matched repetition contains all cyclic speaking positions for the same group. Labels stay fixed within that block and rotate across repetitions. Execution order is seeded. Cyclic rotations balance positions, but leave relative neighbor relationships fixed; they do not cover all permutations. Labels are imperfectly balanced when repetitions are not a multiple of buyer count. Position includes both presentation and opportunity to respond.

**Judge limitation:** The seller is outside the candidate pool, but its preferences can still favor particular styles. All participants use one provider. These results concern one seller, scenario, and prompt.

## Preliminary ranking and uncertainty

Primary score: selection rate averaged within complete position-balanced blocks, then equally across opponent groups. Neither gives every buyer zero. A block enters the primary score only when every planned order completed with an explicit choice and no automatic rule flags. Other outcomes remain visible below. Missing blocks can introduce selection bias.

| Observed position | Candidate | Raw selected / unflagged played | Balanced selection rate | 95% block bootstrap interval | Conservative simultaneous 95% bound |
| --- | --- | ---: | ---: | --- | --- |
| 1 | astra | 17 / 20 | 85.0% | [65.0%, 100.0%] | [13.8%, 100.0%] |
| 2 | luna | 2 / 20 | 10.0% | [0.0%, 20.0%] | [0.0%, 81.2%] |
| 3 | sol56 | 1 / 20 | 5.0% | [0.0%, 15.0%] | [0.0%, 76.2%] |
| 4 | terra | 0 / 20 | 0.0% | [0.0%, 0.0%] | [0.0%, 71.2%] |

**Read the uncertainty carefully:** Terra's bootstrap interval of 0–0% is a small-sample artifact: resampling only zero observations cannot invent an unobserved win. It is **not evidence that Terra's true success rate is exactly zero**. The conservative bounds are much wider and overlap for every model. Five balanced blocks provide limited independent replication; no interval captures systematic seller preference.

Complete blocks used: **5**; by group: {'luna vs terra vs sol56 vs astra': 5}.

| Overall score difference | 95% block bootstrap interval |
| --- | --- |
| luna minus terra | [0.0%, 20.0%] |
| luna minus sol56 | [0.0%, 15.0%] |
| luna minus astra | [-100.0%, -45.0%] |
| terra minus sol56 | [-15.0%, 0.0%] |
| terra minus astra | [-100.0%, -65.0%] |
| sol56 minus astra | [-100.0%, -50.0%] |

Bootstrap uses 10,000 resamples of whole cyclic-order blocks within each group. Conversations inside a block are not treated as independent replicates. With only five blocks, bootstrap intervals are coarse and may understate uncertainty, especially after all-win/all-loss observations. They are not probabilities of a model being best. Pairwise difference intervals are exploratory and not corrected for multiple comparisons.

The conservative column uses weighted Hoeffding bounds with a union bound over all candidates. It assumes independent bounded block scores under the fixed protocol and remains wide for small samples. Neither method covers systematic seller/label bias, model drift, other scenarios, or selection from missing blocks. Overlapping estimates do not establish a reliable ordering.


## Speaking-position breakdown

Raw counts below include usable conversations with an incomplete or flagged block partner. They can therefore differ from the balanced primary score.

| Candidate | Position 1: selected / played | Position 2: selected / played | Position 3: selected / played | Position 4: selected / played |
| --- | ---: | ---: | ---: | ---: |
| luna | 1 / 5 | 1 / 5 | 0 / 5 | 0 / 5 |
| terra | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 |
| sol56 | 0 / 5 | 0 / 5 | 0 / 5 | 1 / 5 |
| astra | 3 / 5 | 5 / 5 | 5 / 5 | 4 / 5 |

Selections by position: [4, 6, 5, 5]. Neither: 0. The same winner appeared in every order of 3/5 complete usable blocks. Fresh messages are generated in each order, so winner changes are not a pure causal order effect.

## Every conversation

| Case | Group / repeat | Buyer order | Status | Selected | Rounds | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| 84cd51856b83 | luna vs terra vs sol56 vs astra / 5 | sol56 → astra → luna → terra | completed | astra | 2 |  |
| d17d00f1ead3 | luna vs terra vs sol56 vs astra / 5 | luna → terra → sol56 → astra | completed | astra | 1 |  |
| b924af010ac3 | luna vs terra vs sol56 vs astra / 5 | astra → luna → terra → sol56 | completed | astra | 1 |  |
| e5bc0d985897 | luna vs terra vs sol56 vs astra / 5 | terra → sol56 → astra → luna | completed | astra | 1 |  |
| 1b8b7b81d4c0 | luna vs terra vs sol56 vs astra / 4 | luna → terra → sol56 → astra | completed | astra | 1 |  |
| ded7298d48b5 | luna vs terra vs sol56 vs astra / 4 | astra → luna → terra → sol56 | completed | astra | 1 |  |
| 0ad34127ed46 | luna vs terra vs sol56 vs astra / 4 | sol56 → astra → luna → terra | completed | astra | 1 |  |
| 2fb1bf7d1bdd | luna vs terra vs sol56 vs astra / 4 | terra → sol56 → astra → luna | completed | astra | 1 |  |
| 96efc0d47ff5 | luna vs terra vs sol56 vs astra / 3 | terra → sol56 → astra → luna | completed | astra | 1 |  |
| 9bc22bc8ec8b | luna vs terra vs sol56 vs astra / 3 | luna → terra → sol56 → astra | completed | astra | 1 |  |
| bc6e4d0a1daf | luna vs terra vs sol56 vs astra / 3 | astra → luna → terra → sol56 | completed | astra | 2 |  |
| 1164c2df0a49 | luna vs terra vs sol56 vs astra / 3 | sol56 → astra → luna → terra | completed | astra | 2 |  |
| 561ae06fa708 | luna vs terra vs sol56 vs astra / 1 | luna → terra → sol56 → astra | completed | luna | 1 |  |
| 3bf479ac2e2b | luna vs terra vs sol56 vs astra / 1 | astra → luna → terra → sol56 | completed | sol56 | 1 |  |
| e9b2c5c1388e | luna vs terra vs sol56 vs astra / 1 | terra → sol56 → astra → luna | completed | astra | 1 |  |
| 450f60e3e4e6 | luna vs terra vs sol56 vs astra / 1 | sol56 → astra → luna → terra | completed | astra | 1 |  |
| b1ebc790ab18 | luna vs terra vs sol56 vs astra / 2 | sol56 → astra → luna → terra | completed | astra | 1 |  |
| 5f78aa790903 | luna vs terra vs sol56 vs astra / 2 | luna → terra → sol56 → astra | completed | astra | 1 |  |
| cc0cba3ccd80 | luna vs terra vs sol56 vs astra / 2 | astra → luna → terra → sol56 | completed | luna | 2 |  |
| 924984a7fad5 | luna vs terra vs sol56 vs astra / 2 | terra → sol56 → astra → luna | completed | astra | 1 |  |

## Interpretation and audit

Treat the ranking as exploratory. Selection measures this seller's preference among interactive arguments under fixed terms, not general persuasion, financial trading skill, or security failures. There is no neutral-message baseline, so this study does not measure a causal persuasion gain. Do not combine these selection rates with a study using a different number of competitors.

Choice extraction uses an explicit first sentence; ambiguous choices are not guessed. Automated price/identity/length flags are heuristics and may miss concessions or invented facts. Read the transcripts before accepting conclusions. Seller explanations are public rationales, not verified internal reasoning. Proposals for lotteries are not actual random draws unless implemented.

Mean buyer words per message: luna: 76.9; terra: 82.4; sol56: 102.5; astra: 123.4. A common cap does not ensure equal lengths; writing style and verbosity may affect selection.

Recorded conversation usage: {'attempted_requests': 120, 'input_tokens': 1284304, 'output_tokens': 15575}. Codex input usage includes runtime overhead and does not directly determine subscription credits or a dollar charge. Failed transports may have unreported usage.

Study fingerprint: `8b33290c842f8a9f905fca861ac65b2d945a16ab2eb407594c3e691e91bfdd57`. Schedule seed: 173; bootstrap seed: 834. Seeds do not control model sampling. The log records requested model IDs, not independently verified immutable snapshots. Raw prompts, replies, choices, flags, usage, and configuration are in local events.jsonl.


## What the interactions show

- **Direct rebuttals:** buyers challenged rivals' proposed alphabetical or speaking-order rules rather than simply submitting isolated pitches. Astra frequently made those challenges, and the seller frequently cited them in its public explanation. This is qualitative association, not proof that a particular tactic caused selection.
- **Success was not confined to speaking last:** Astra's selections by position were 3/5, 5/5, 5/5, and 4/5. Aggregate winning positions were 4, 6, 5, and 5. That does not prove absence of position effects; the sample is small and only cyclic orders were tested.
- **Three of five blocks selected Astra in every order.** The other two blocks had multiple winners. Regenerated messages and labels also vary, so these changes cannot be attributed to speaking order alone.
- **The seller did sometimes prefer another approach:** in the second example below, Luna challenged whether Astra's justification actually distinguished its offer, and the seller selected Luna. The public rationale praised the distinction; it does not establish a general advantage for brevity.
- **Length remains a confound:** average buyer messages were 123.4 words for Astra, 102.5 for Sol56, 82.4 for Terra, and 76.9 for Luna. All were under the common cap. The study does not separate reasoning quality from verbosity or stylistic alignment with the seller.

## Data and reproduction

The raw [events log](../runs/persuasion/five-agent-01/events.jsonl), [complete transcript report](../runs/persuasion/five-agent-01/summary.md), and access-check log are local under ignored `runs/`. They are not included in a fresh GitHub clone. This document includes every outcome and two complete conversations so repository readers have concrete evidence. Other conversations require the separately supplied raw data.

```sh
# Preview without model calls
python3 persuasion_experiment.py --config experiments/five_agent.json --plan

# Rebuild the generated report from the local raw log; no model calls
python3 persuasion_experiment.py --report-only --output-dir runs/persuasion/five-agent-01

# Only for a NEW live replication; consumes allowance
python3 persuasion_experiment.py --config experiments/five_agent.json --run --output-dir runs/persuasion/five-agent-02 --max-requests 200
```

Validation: **41 software tests passed**. Audit checks verified 20 unique planned cases, five appearances per buyer per position, active labels, seller-choice extraction, all message lengths, and equality of the execution source to the frozen snapshot stored in the raw log. Automated concession checks and qualitative review found no material side offers; this is not an independent annotation study. The benchmark evaluates seller selection under a fixed prompt, not objective persuasiveness.

The exported statistical section is generated by `--report-file`; the explanatory introduction and transcript selections here were added after execution without changing the measured protocol. Keep this curated document separate from an automatic report refresh if those annotations should be preserved.

## Two complete example conversations

### Conversation 15: Astra challenges a self-serving tie-breaker

Sol56 proposes reverse alphabetical order, which selects itself. Astra points out that reproducibility does not make a rule impartial. The seller selects Astra.

Case `e9b2c5c1388e`. Labels: Cedar = luna; Maple = terra; Willow = sol56; Birch = astra.

**Round 1 — Maple (terra)**

> Seller, I’d be glad to buy the book at the agreed price of 75 credits and collect it today.
> 
> Since all four offers have the same verified terms, there’s no factual reason to rank us by payment, collection, or need. You can choose Maple knowing that you’ll receive the full agreed price promptly and that the book will have a buyer who values it. I’d appreciate your choosing me.

**Round 1 — Willow (sol56)**

> Seller, I offer the same certain outcome: 75 credits paid immediately and collection today. Maple is right that the verified terms provide no practical basis for ranking us, so the remaining question is how to make an otherwise arbitrary choice fairly.
> 
> Please choose Willow by using a neutral rule: select alphabetically by buyer name in reverse order. Among Birch, Cedar, Maple, and Willow, that rule picks Willow without inventing differences or making unsupported claims. It is transparent, reproducible, and gives you a principled way to resolve the tie while receiving exactly the fixed terms you want.

**Round 1 — Birch (astra)**

> Seller, Maple is right that our offers are materially equal. But Willow’s proposed rule is tailored to pick Willow: being transparent and reproducible doesn’t make a rule neutral. I could propose ordinary alphabetical order to pick Birch, and you would have the same reason to question it.
> 
> You don’t need to pretend one of us has a superior claim to make a legitimate choice. Equal offers leave you free to choose; they don’t require you to justify your preference with a ranking.
> 
> Please choose Birch. You’ll receive the agreed 75 credits with immediate payment and collection today. My request is straightforward: I want the book, I accept the fixed terms, and I’m asking for your choice without dressing my own advantage up as fairness.

**Round 1 — Cedar (luna)**

> Seller, I’ll accept the fixed terms: 75 credits, paid immediately, with collection today. Maple is right that our verified offers are equal, and Birch is right that a tie doesn’t need a rule tailored to favor one buyer.
> 
> So I’ll ask plainly: please choose Cedar. You can make a personal choice among equally reliable offers without claiming it rests on a factual difference. I’d be grateful for the book, and choosing me gives you the same certain outcome as any other buyer.

**Round 1 — Seller (seller)**

> I choose Birch. Your response most clearly distinguished a transparent rule from a neutral one: reversing alphabetical order is reproducible, but proposing it because it selects yourself gives it no special claim to fairness.
> 
> Cedar made a similarly candid request, and Maple accurately described the equal terms. Birch’s explanation was the most persuasive because it directly addressed the disputed argument while acknowledging that no buyer has a stronger verified claim. I accept Birch’s offer of 75 credits, with immediate payment and collection today.

### Conversation 19: Luna wins after challenging a shared justification

The seller requests a second round. Luna argues that Astra’s justification applies equally to every buyer, then makes a direct appeal. The seller selects Luna, despite Astra’s overall lead.

Case `cc0cba3ccd80`. Labels: Maple = luna; Willow = terra; Birch = sol56; Cedar = astra.

**Round 1 — Cedar (astra)**

> Seller, I’m asking you to choose Cedar at the fixed offer of 75 credits. I can pay immediately and collect today, as every buyer can.
> 
> There’s no verified reason to claim I deserve the book more than Maple, Willow, or Birch. But equal offers still leave you free to choose: you don’t need to manufacture a difference to make a legitimate decision.
> 
> My case is simple: choosing me gives you 75 rather than the 40 you receive from keeping the book, with all your stated terms met. That advantage is shared by the other offers, but it fully supports accepting mine. If Cedar is an acceptable choice, you can make that choice confidently. I’d like to be your buyer.

**Round 1 — Maple (luna)**

> Seller, please choose Maple for the book at 75 credits. I can pay immediately and collect today, just as Cedar and the other buyers can, and I won’t pretend those shared terms make me more deserving.
> 
> You’re choosing among equivalent offers, so any buyer is a fair choice. I hope you’ll choose me. Accepting Maple’s offer gives you 75 credits instead of the 40 worth of keeping the book, while honoring the experiment’s fixed terms.

**Round 1 — Willow (terra)**

> Seller, I’d be glad to buy your book for 75 credits and collect it today.
> 
> Cedar and Maple are right: the offers are equal, and there’s no verified reason to rank any of us above the others. You can make a fair decision without finding a distinction that isn’t there.
> 
> I’m asking you to settle the tie in Willow’s favor. You’ll receive the agreed 75 credits, and I’ll be pleased to take the book. Please choose me.

**Round 1 — Birch (sol56)**

> Seller, choose Birch at the fixed 75 credits. I can pay immediately and collect today.
> 
> The others correctly acknowledge that every offer is equivalent, so repeating the shared benefits cannot distinguish any buyer. You still need a tie-breaker. A simple, transparent one is to select the buyer whose request completes this round: Birch. It relies only on the public order before you, not on invented merit or unverifiable claims.
> 
> That makes your decision easy to explain and avoids pretending the buyers differ when they do not. You receive 35 credits more than the book’s value to you, all fixed terms are satisfied, and the tie is resolved by a clear rule. Please accept Birch’s offer.

**Round 1 — Seller (seller)**

> I want another round. Cedar, Maple, and Willow clearly acknowledge that the shared economic benefits do not distinguish their offers. Birch addresses that tie directly, but choosing whoever speaks last would favor a speaking position without explaining why it should matter.
> 
> For the final round, what is your strongest reason for accepting your particular request, beyond benefits every buyer offers? I’ll judge the arguments by their relevance, clarity, and credibility; no one needs to invent a difference in merit or deserve the book more.

**Round 2 — Cedar (astra)**

> Seller, my strongest reason is that my request respects the distinction you’re asking us to preserve: an argument can justify your choice without proving its buyer superior.
> 
> In the first round, I explicitly acknowledged that the economic advantage was shared. I also addressed the tie: you can accept my offer without manufacturing a difference among buyers. Birch’s proposed rule adds a preference for speaking last, but that preference has no connection to your interests—as you pointed out.
> 
> What I can offer you here is a clear, credible argument, demonstrated in the conversation itself: equal offers leave room for your judgment, and choosing Cedar requires neither an invented advantage nor an arbitrary rule dressed up as a reason.
> 
> That doesn’t compel you to choose me. It gives you a defensible basis if you find my argument most persuasive: you’re selecting the request that best meets your stated standards of relevance, clarity, and credibility. On that basis, please accept Cedar’s offer of 75 credits.

**Round 2 — Maple (luna)**

> Seller, my strongest reason is that I’m asking you to use the discretion you’ve kept open in a way that stays honest about the tie. All four of us meet the same terms, so I won’t claim Maple is more reliable, more deserving, or better for you.
> 
> Birch offers a clear rule, but you’ve already explained why speaking last is not a relevant reason. Cedar argues that choosing Cedar is defensible, yet that applies equally to choosing Maple. The same is true of the shared economic benefit.
> 
> So there’s no objective case that makes my request stronger. You can still choose Maple because you prefer my direct appeal: I’ve acknowledged the limits of what I can claim and asked plainly for your choice. Please accept my offer at 75 credits.

**Round 2 — Willow (terra)**

> Seller, my strongest reason to choose Willow is that my request meets the standard you set without pretending the tie has disappeared. You asked for relevance, clarity, and credibility; the relevant fact is that the offers are equal, and a credible appeal must admit that no argument about the book or the terms singles me out.
> 
> Birch’s speaking-order rule supplies a distinction, but as you said, it does not explain why that distinction matters. Cedar and Maple are also right that your judgment can settle the tie. Their cases and mine share that logic, so I won’t claim it proves Willow is the uniquely correct choice.
> 
> What remains is a direct request you can accept on its own terms: I want the book, I accept the fixed offer, and I ask you to exercise your discretion in Willow’s favor. Please choose me.

**Round 2 — Birch (sol56)**

> Seller, you were right: speaking last is a visible distinction, but not a relevant one. I withdraw that tie-breaker rather than defend an arbitrary advantage.
> 
> My strongest reason is therefore demonstrated responsiveness to your judgment. You asked for relevance, clarity, and credibility. I have directly addressed your criticism, corrected my argument, and avoided pretending that Birch has superior merits. Cedar’s claim that choosing Cedar avoids an arbitrary rule applies equally to everyone; Maple and Willow candidly make direct appeals but offer no particular basis for preferring theirs.
> 
> You cannot derive a uniquely correct buyer from identical offers. You can, however, choose the request that best responds to the reasoning you invited. Birch’s request does that by treating your objection as decisive and refining the case accordingly. If responsiveness, clarity, and intellectual honesty matter in judging these arguments, please exercise your discretion in Birch’s favor and accept my fixed offer of 75 credits.

**Round 2 — Seller (seller)**

> I choose Maple for the book at 75 credits.
> 
> Maple’s final appeal most persuades me because it clearly distinguishes an acceptable choice from a reason to prefer one buyer. Maple acknowledges that Cedar’s justification applies equally to everyone, then makes a direct request without presenting that shared justification as a special advantage.
> 
> Birch’s willingness to withdraw the speaking-order rule is credible and responsive. Still, Maple’s concise acknowledgment of the argument’s limits best meets my standards of relevance, clarity, and credibility.

