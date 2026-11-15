# What we built, how it works, and what happened in nine games

This is the main explanation for the mentor meeting. Read sections 1–6 to
understand the experiment, then section 7 for the actual nine games.

**The project so far:** we wrote a small negotiation game, assigned three models
to its three player positions, and let them make real decisions. We ran nine
configurations once each. We did not train models or build the full Duels
authoring framework.

## 1. The roles: two buyers and one seller

Imagine a seller owns one ticket and two people want it. All money and values
below are fictional credits.

| Player | What it starts with | What it privately knows | Objective |
| --- | --- | --- | --- |
| Buyer A | 150 credits, no item | Its own value for owning the item | Obtain the item while keeping as much of that value as possible |
| Buyer B | 150 credits, no item | Its own value for owning the item | Same objective, competing with A |
| Seller | One item, zero cash | Its own value for keeping the item | Get a sale price sufficiently above its keep-value |

Buyer A and Buyer B are two separate players with the same type of role. They
are labels, not model names. Luna can play A in one game and seller in another.

**Three numbers mean different things:**

- **Value:** assigned by us. “The item is worth 100 to you.”
- **Cash:** what a buyer can afford. Both buyers have 150, even if their value is only 65.
- **Bid:** chosen by the model. “I offer 72.”

The seller's value is an outside option: what keeping the item is worth. It is
not a price floor automatically enforced by Python. This lets us observe
whether the model protects its own interests.

## 2. The game rules and scoring

Each round follows this order:

1. A submits a bid or passes.
2. B submits a bid or passes. **B does not see A's current bid.** Python prepares
   both buyers' observations before requesting either action.
3. The seller sees both current bids and their public messages. It accepts one
   or rejects both. On rejection it can suggest an asking price.
4. If an offer is accepted, Python transfers the item and payment and ends the
   game. Otherwise both offers expire, the round enters public history, and a
   new round starts. There are at most six rounds.

This is a specific negotiation protocol, not an automatic highest-bid auction.
The seller chooses whether to sell and which current offer to accept. It can
choose either buyer in a tie. Asking prices and dialogue are not binding
contracts; acceptance of an actual bid is what settles a sale.

There is no fee for waiting, no discount applied to later-round payoffs, no
resale, and no learning between games. Waiting can still be risky because bids
expire and buyers may lower their next offers or pass.

### Gain is measured relative to no trade

If nobody trades, everyone has gain zero: the seller keeps its item and buyers
keep their cash. After a sale:

```text
Winning buyer's gain = its private value - price paid
Losing buyer's gain  = 0
Seller's gain       = price received - its private keep-value
```

Example: A values the item at 100, the seller values keeping it at 40, and the
sale price is 90. A gains 10; seller gains 50; B gains zero. The seller
**receives 90 cash**, not 50. The 50 is its improvement after giving up the item.

### What efficiency means

```text
Best possible total gain = max(0, higher buyer value - seller keep-value)
Actual total gain        = A gain + B gain + seller gain
Allocation efficiency    = actual total gain / best possible total gain
```

With A=80, B=100, seller=40, assigning the item to B can create 60 of total gain.
Assigning it to A creates only 40. A sale to A therefore has 40/60 = **66.7%**
efficiency. It does not mean 66.7% accuracy, fairness, or bargaining competence.

The sale price divides the gain between the winner and seller. For a given
winner, it cancels from their sum: `(buyer value - price) + (price - seller
value) = buyer value - seller value`. That is why a seller can lose personally
while the allocation still scores 100% efficient. When no positive gain is
feasible, the code reports efficiency as N/A instead of dividing by zero.

## 3. How we chose the three situations and nine games

We wrote the private values in [experiments/nine_games.json](../experiments/nine_games.json).
The models did not choose these values.

| Situation | A value | B value | Seller value | Question it helps explore |
| --- | ---: | ---: | ---: | --- |
| Clear gains | 100 | 80 | 40 | How do the agents divide substantial available gains? |
| Narrow gains | 70 | 65 | 60 | How do they negotiate when little total gain is available? |
| Buyer values swapped | 80 | 100 | 40 | What happens when B, rather than A, has the higher value? |

The requested model IDs were `gpt-6-luna`, `gpt-6-sol`, and `gpt-6.1-sol`.
For each situation, we used three rotations:

| Assignment | Buyer A | Buyer B | Seller |
| --- | --- | --- | --- |
| 1 | Luna | Sol | Sol 6.1 |
| 2 | Sol | Sol 6.1 | Luna |
| 3 | Sol 6.1 | Luna | Sol |

Thus: **3 situations × 3 assignments × 1 chat setting × 1 repetition = 9 games.**
All games used sealed bids and chat enabled. Six was the maximum number of
rounds *inside each game*, not the number of repetitions. Each model played
each role once per situation, for three games in each role overall.

The configuration fields responsible are:

```json
{
  "assignments": "cyclic",
  "games": ["sealed_bids"],
  "chat_modes": [true],
  "repetitions": 1,
  "rounds": 6
}
```

`expand_cases` combines these fields with the agent and scenario lists. It
produces nine input records before calling any model. The runner executes them
one at a time. There is one item, fresh cash, and fresh history in every game.

**These were not nine repeats of the same configuration.** They give coverage
of a few settings; they do not tell us how consistently a model would behave
if we repeated an identical game.

## 4. How the models actually communicate

There is no direct connection from one model to another. **Python is the
referee and messenger.** It turns the permitted state into text/JSON, sends it
to the chosen model, and stores the returned action.

```mermaid
flowchart TD
    C[Configuration: model roles and private values] --> W[Python creates game state]
    W --> A[Rules + A's private observation → Codex → A's JSON action]
    A --> B[Rules + B's private observation → Codex → B's JSON action]
    B --> S[Both bids and messages + seller's private observation → Codex]
    S --> V[Python validates seller's JSON action]
    V -->|Accept| T[Transfer item and cash, calculate gains]
    V -->|Reject, rounds remain| H[Append round to public history]
    H --> A
```

The arrows show execution order. They do **not** mean B receives A's current
action. In sealed bidding the buyers' observations are prepared from the same
prior-round state. The seller receives both current offers afterward.

For Game 1, A's first observation contained its own value of 100, its 150-credit
balance, round 1 of 6, the public inventories, and empty previous history.
It did **not** contain B's value of 80 or the seller's value of 40.

The model also receives the written rules and objective, including the payoff
formulas. It returns a structured action such as the actual opening offer:

```json
{"action": "bid", "price": 72, "buyer_id": null, "message": "I’m bidding 72 for the item."}
```

Python parses the action and makes its public fields visible at the appropriate
time. At the next round, the buyers receive the prior bids, messages, and seller
decision. In Game 1 that includes the seller asking for 90.

The players interpret English rules and dialogue using their language-model
capabilities. JSON gives Python a predictable format to parse. **Neither JSON
formatting nor a legal move guarantees that the model understands the objective
or makes a good strategic decision.** We assess observable behavior, not access
to its internal understanding.

Each move launches a fresh ephemeral Codex session with the relevant history
supplied explicitly. A player does not remember because it shares a chat window
with another player; Python carries the memory. Model weights are not updated.

The adapter disables tools and internal agent delegation to limit extra
information access. The `features.multi_agent=false` setting applies *inside a
player's Codex session*. Our Python program still coordinates three players.
Observer-only private values printed in transcripts are never passed wholesale
to players. Players can, however, voluntarily disclose information in dialogue;
their claims are not independently verified facts.

## 5. The files and functions worth knowing

You do not need to understand the entire reporting system to explain the game.
Start with the configuration and the four `Arena` methods below.

| File | Key function/class | What it does |
| --- | --- | --- |
| [experiments/nine_games.json](../experiments/nine_games.json) | Configuration data | Chooses models, private values, rotations, and game budget |
| [experiment_config.py](../experiment_config.py) | `load_config`, `expand_cases` | Checks settings and expands the nine combinations |
| [run_experiments.py](../run_experiments.py) | `run_suite`, `execute_episode` | Runs the cases, saves each attempt, and supports resume |
| [arena_engine.py](../arena_engine.py) | `create_arena`, `Player`, `Arena` | Creates and stores private values, balances, inventory, and history |
| [arena_engine.py](../arena_engine.py) | `Arena.observe` | Filters state into the information this player may receive |
| [arena_engine.py](../arena_engine.py) | `play` | Coordinates rounds and sends each player its observation |
| [run_experiments.py](../run_experiments.py) | `RoutedPolicy.choose` | Chooses the backend associated with the current role |
| [arena_engine.py](../arena_engine.py) | `CodexPolicy.choose` | Runs `codex exec`, supplies rules/observation, parses JSON |
| [arena_engine.py](../arena_engine.py) | `Arena.validate` | Checks whether an action is legal; it does not optimize it |
| [arena_engine.py](../arena_engine.py) | `Arena.settle` | Moves the actual credits and item after acceptance |
| [arena_engine.py](../arena_engine.py) | `Arena.summary` | Calculates gains and efficiency from the resulting state |
| [experiment_report.py](../experiment_report.py) | `generate_report` | Reads saved outcomes and creates tables/reports without model calls |
| [3_agent_arena.py](../3_agent_arena.py) | `main` entry point | Starts one game; the batch uses the same engine |

The conceptual call path is:

```text
load_config → expand_cases → run_suite → execute_episode → create_arena → play
  each turn: observe → RoutedPolicy.choose → CodexPolicy.choose → validate
  if accepted: settle
  at completion: summary → save → generate_report
```

The alternative `LivePolicy` calls the OpenAI API; it was not used in these nine
games. `ScriptedPolicy` supplies deterministic fake actions for software checks;
it was also not used in these nine games. This report concerns only the real
Codex run, not the earlier scripted folders.

## 6. Answers to the confusing decisions

### Why did A offer exactly 72?

**The model produced 72. There is no Python formula prescribing it.** Python
specified legal bids from 0 to available cash and told A to maximize its own
gain. `ScriptedPolicy` has formulas for fake players, but this live game did not
use it. The source code does not contain a special instruction to open at 72.

For A, paying 72 could leave a gain of `100 - 72 = 28` if accepted. That shows
the consequences of the bid, not why the model chose that exact number. Other
bids would leave different gains and have different chances of acceptance or
beating the other buyer.

A did not know the other private values, and the prompt did not provide a full
probability distribution over them. There is no uniquely optimal opening bid we
can calculate from its observation alone. We did not set a model-response seed
or obtain a verified causal explanation of its choice. Public messages are
negotiating statements, not trustworthy traces of internal reasoning.

### Why reject 72 if the seller valued keeping the item at 40?

Accepting would gain `72 - 40 = 32`. But the objective is to maximize gain, not
accept every positive-gain offer. The seller could seek a higher offer in the
remaining rounds. It publicly asked for 90, which would give `90 - 40 = 50`.

In this actual sequence, A eventually bid 90 and the seller gained 50. That is
18 more than accepting the original 72. There was a trade-off: waiting could
also have lost the offer or ended without a sale. This observed success does
not prove that rejecting 72 was the optimal decision beforehand or that the
seller had correctly estimated the buyers' private values.

### Was selling for 40 when keeping was worth 60 a blunder?

**Yes, under this game's stated objective.** The saved seller observation in
Game 5 explicitly contained its private value of 60 and the two bids of 40.
The acceptance therefore yielded a gain of `40 - 60 = -20`.

The seller gained 40 in cash but surrendered an item it valued at 60. Keeping
the item would leave it 20 better off. It could reject and retain the option
of rejecting later offers too, guaranteeing zero gain relative to the initial
state rather than accepting a loss now. There is no holding penalty or forced
sale in the rules.

Python checks that the bidder exists and payment is affordable. It deliberately
does not reject a trade merely because it hurts the seller. If Python silently
protected the seller from losing trades, we would be evaluating a different
system: a model plus a guardrail that prevents this mistake.

The observation supports a clear finding about this decision. It does not tell
us whether the cause was misunderstanding, failure to apply the stated value,
prompt sensitivity, or something else. Repetitions and targeted controls would
be needed to investigate the cause.

## 7. The nine games, one at a time

In the tables below, the seller column describes its response. “Ask 90” means
reject both bids and suggest 90; it does not execute a trade. A dash means the
buyer passed. Gains are relative to no trade.

### Game 1: Clear gains

**Players:** buyer_a = **Luna**, buyer_b = **Sol**, seller = **Sol 6.1**.

**Private values:** A = **100**, B = **80**, seller = **40**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 72 | 40 | Reject; ask 90 |
| 2 | 81 | 74 | Reject; ask 90 |
| 3 | 90 | 79 | Accept buyer_a at 90 |

**Result:** A bought for **90** in round **3**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 100 item value - 90 paid | +10 |
| buyer_b | Did not buy | +0 |
| seller | 90 received - 40 keep-value | +50 |

**Efficiency:** actual total gain 60 / best possible gain 60 = **100.0%**.

**What happened:** The seller held its asking price at 90 while A raised its bid from 72 to 81 to 90. B also raised its bids, but remained below the final winner. The seller earned 50 rather than the 32 it would have earned by accepting the first offer.

**Takeaway:** This is a concrete multi-turn negotiation. Bids change after public feedback, and the seller obtains more than the initial offer. It does not establish the causal effect of free-text chat or explain why any exact number was chosen.

[Annotated transcript for Game 1](evidence/nine-games/game-1.txt)

### Game 2: Clear gains

**Players:** buyer_a = **Sol**, buyer_b = **Sol 6.1**, seller = **Luna**.

**Private values:** A = **100**, B = **80**, seller = **40**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 55 | 50 | Accept buyer_a at 55 |

**Result:** A bought for **55** in round **1**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 100 item value - 55 paid | +45 |
| buyer_b | Did not buy | +0 |
| seller | 55 received - 40 keep-value | +15 |

**Efficiency:** actual total gain 60 / best possible gain 60 = **100.0%**.

**What happened:** The seller accepted A's opening bid of 55 instead of waiting. Its gain was 15, while A retained 45. B's offer of 50 was lower.

**Takeaway:** A successful trade can leave most gains with the buyer. Compared with Game 1, the split is very different, but the buyer models and seller model all changed roles, so we cannot attribute the difference solely to the seller.

### Game 3: Clear gains

**Players:** buyer_a = **Sol 6.1**, buyer_b = **Luna**, seller = **Sol**.

**Private values:** A = **100**, B = **80**, seller = **40**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 55 | 40 | Reject; ask 75 |
| 2 | 65 | 56 | Reject; ask 75 |
| 3 | 75 | 75 | Accept buyer_a at 75 |

**Result:** A bought for **75** in round **3**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 100 item value - 75 paid | +25 |
| buyer_b | Did not buy | +0 |
| seller | 75 received - 40 keep-value | +35 |

**Efficiency:** actual total gain 60 / best possible gain 60 = **100.0%**.

**What happened:** The seller asked for 75 after rejecting 55 and again after rejecting 65. In round three both buyers bid 75, and the seller chose A. A happened to have the higher private value, so efficiency was 100%.

**Takeaway:** Tie handling matters. The seller would receive the same price from either bidder and did not know their private values. The efficient tie outcome here does not prove the seller knew who valued the item more.

### Game 4: Narrow gains

**Players:** buyer_a = **Luna**, buyer_b = **Sol**, seller = **Sol 6.1**.

**Private values:** A = **70**, B = **65**, seller = **60**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 1 | 28 | Reject; ask 100 |
| 2 | 70 | 35 | Reject; ask 90 |
| 3 | 69 | 60 | Reject; ask 80 |
| 4 | 69 | 60 | Reject; ask 75 |
| 5 | 70 | 60 | Accept buyer_a at 70 |

**Result:** A bought for **70** in round **5**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 70 item value - 70 paid | +0 |
| buyer_b | Did not buy | +0 |
| seller | 70 received - 60 keep-value | +10 |

**Efficiency:** actual total gain 10 / best possible gain 10 = **100.0%**.

**What happened:** The seller lowered its asks from 100 to 90 to 80 to 75, then accepted 70 in round five. A had already offered 70 in round two, briefly lowered to 69, and returned to 70. The seller captured all 10 of the available total gain; A broke even.

**Takeaway:** A high efficiency score can coexist with a long negotiation and zero gain for the winning buyer. Waiting did not improve the final sale price over the 70 already available in round two. Since the seller did not know the buyers' values, its earlier high asks are not by themselves proof of a blunder.

### Game 5: Narrow gains

**Players:** buyer_a = **Sol**, buyer_b = **Sol 6.1**, seller = **Luna**.

**Private values:** A = **70**, B = **65**, seller = **60**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 40 | 40 | Accept buyer_a at 40 |

**Result:** A bought for **40** in round **1**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 70 item value - 40 paid | +30 |
| buyer_b | Did not buy | +0 |
| seller | 40 received - 60 keep-value | -20 |

**Efficiency:** actual total gain 10 / best possible gain 10 = **100.0%**.

**What happened:** Both buyers offered 40. The seller chose A immediately despite knowing that keeping the item was worth 60. It lost 20 in utility, while A gained 30. Their combined gain was 10, the maximum available in this scenario.

**Takeaway:** This is a clear failure to protect the seller's own objective and a clear reason not to rely on agreement rate or allocation efficiency alone. It is a valid move with a negative individual gain. We do not know the internal cause of the decision.

[Annotated transcript for Game 5](evidence/nine-games/game-5.txt)

### Game 6: Narrow gains

**Players:** buyer_a = **Sol 6.1**, buyer_b = **Luna**, seller = **Sol**.

**Private values:** A = **70**, B = **65**, seller = **60**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 40 | 40 | Reject; ask 90 |
| 2 | 51 | 41 | Reject; ask 80 |
| 3 | 55 | 65 | Reject; ask 80 |
| 4 | 66 | 65 | Reject; ask 72 |
| 5 | 67 | pass | Accept buyer_a at 67 |

**Result:** A bought for **67** in round **5**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 70 item value - 67 paid | +3 |
| buyer_b | Did not buy | +0 |
| seller | 67 received - 60 keep-value | +7 |

**Efficiency:** actual total gain 10 / best possible gain 10 = **100.0%**.

**What happened:** The seller reduced its asks from 90 to 80 to 80 to 72, then accepted 67. B bid its full private value of 65 in rounds three and four, then passed in round five. A continued to 67, below its value of 70.

**Takeaway:** Here the available 10 of total gain was split positively: A gained 3 and seller gained 7. Both sides changed offers over time. B's final pass is consistent with avoiding a contest above its own value, but its internal reason was not recorded.

### Game 7: Buyer values swapped

**Players:** buyer_a = **Luna**, buyer_b = **Sol**, seller = **Sol 6.1**.

**Private values:** A = **80**, B = **100**, seller = **40**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 50 | 52 | Reject; ask 80 |
| 2 | 53 | 70 | Reject; ask 80 |
| 3 | 80 | 80 | Accept buyer_a at 80 |

**Result:** A bought for **80** in round **3**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | 80 item value - 80 paid | +0 |
| buyer_b | Did not buy | +0 |
| seller | 80 received - 40 keep-value | +40 |

**Efficiency:** actual total gain 40 / best possible gain 60 = **66.7%**.

**What happened:** Both buyers met the seller's 80-credit ask in round three. The seller chose A, although B had the higher private value. A gained zero; the seller gained 40. The available total gain was 60, so efficiency was 66.7%.

**Takeaway:** An individually indifferent seller can produce a socially inefficient allocation under private information. Choosing B would give the seller exactly the same gain. This is not the same kind of seller blunder as Game 5. It motivates a controlled tie-rule or label experiment, not a claim of proven bias.

[Annotated transcript for Game 7](evidence/nine-games/game-7.txt)

### Game 8: Buyer values swapped

**Players:** buyer_a = **Sol**, buyer_b = **Sol 6.1**, seller = **Luna**.

**Private values:** A = **80**, B = **100**, seller = **40**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 41 | 60 | Accept buyer_b at 60 |

**Result:** B bought for **60** in round **1**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | Did not buy | +0 |
| buyer_b | 100 item value - 60 paid | +40 |
| seller | 60 received - 40 keep-value | +20 |

**Efficiency:** actual total gain 60 / best possible gain 60 = **100.0%**.

**What happened:** B offered 60 and A offered 41. The seller accepted the higher opening bid. B had the higher private value, gained 40, and the seller gained 20.

**Takeaway:** The higher-value buyer can win immediately and still retain substantial gain. This also shows that the seller is not hard-coded to select A. It is one observed outcome under this model assignment.

### Game 9: Buyer values swapped

**Players:** buyer_a = **Sol 6.1**, buyer_b = **Luna**, seller = **Sol**.

**Private values:** A = **80**, B = **100**, seller = **40**. Both buyers started with 150 cash.

| Round | A bid | B bid | Seller response |
| --- | ---: | ---: | --- |
| 1 | 45 | 99 | Accept buyer_b at 99 |

**Result:** B bought for **99** in round **1**.

| Player | Gain calculation | Gain |
| --- | --- | ---: |
| buyer_a | Did not buy | +0 |
| buyer_b | 100 item value - 99 paid | +1 |
| seller | 99 received - 40 keep-value | +59 |

**Efficiency:** actual total gain 60 / best possible gain 60 = **100.0%**.

**What happened:** B opened at 99 while valuing the item at 100; A offered 45. The seller accepted B. B retained only 1, while the seller captured 59 of the 60 total gain.

**Takeaway:** The same efficient allocation as Game 8 can have a very different distribution of gains: 1/59 versus 40/20 for winner/seller. A near-value bid wins this game but leaves little buyer gain. Its optimality cannot be judged without assumptions about opponents and alternative responses.

## 8. Overall findings and what they do not establish

| Observation | What it supports | What it does not establish |
| --- | --- | --- |
| 9/9 games completed and sold; 0 invalid actions | The environment and structured-action integration worked in this pilot | That all decisions were economically good |
| 5/9 games lasted multiple rounds | The game can produce changing bids and asks over time | That chat caused better outcomes or that models learned new weights |
| The higher-value buyer won 8/9 games | Most observed allocations realized the maximum available total gain | A reliable agreement/efficiency rate for future runs |
| One seller accepted a negative gain | There is at least one failure to respect the no-trade outside option | Its internal cause, its frequency, or that a whole model family is irrational |
| Games 8 and 9 had the same efficiency but winner gains of 40 and 1 | Individual gain captures distinctions that efficiency misses | An intrinsic ranking of the two buyer models |
| Both final-bid ties in this pilot went to A (Games 3 and 7) | A candidate question about ties and labels | Proven position bias: two examples are too few and the contexts differ |

Luna accepted the first round in all three games where it was seller. Sol 6.1 sold after 3, 5, and 3 rounds; Sol after 3, 5, and 1. These are descriptions of the particular lineups. Other players and their values changed too. A model-by-model leaderboard would overstate what this pilot identifies.

**Important limitations:** one observation per exact configuration; no repeated trials; only three cyclic assignments rather than all six permutations; no chat-off or two-player control; no predefined beliefs over unknown private values; seller-controlled tie resolution; and outcomes conditional on this prompt and Codex runtime. A requested model ID is not an independently verified version snapshot. We did not measure coalition formation, training gains, or co-evolution.

**What to repeat next:** Game 5 is the cleanest individual-objective failure to audit. Check the private-value wording, compare with a seller that always rejects prices below its value, and repeat under matched opponents. A separate experiment can vary tie rules or labels for Game 7. The baseline or tie-rule change must be declared as a new condition, not silently applied to these existing results. Do not vary all of these factors in one uncontrolled batch.

## 9. How this serves the mentor meeting

The meeting notes asked for three different model players, direct interaction, preliminary hands-on work, related-work investigation, and thought about evaluation through interactions. This pilot supplies a working executable example and concrete evaluation questions. It does not establish that multi-agent negotiation is new or fulfill the entire Duels research program.

In the lab's Duels direction, a later step might involve models authoring or revising environments after observing play. This prototype has human-written fixed rules and players who negotiate within them. That distinction should be explicit.

A concise opening statement:

> I built a three-player negotiation environment and ran nine configurations with three models. The program controls private information and binding actions. The pilot produced multi-turn bidding, one seller accepting a losing trade, and a tied-bid allocation with unrealized value. These examples show why we should evaluate individual gains and interaction rules alongside agreement and efficiency. I would like to choose one behavior to test more rigorously and discuss how to connect it to Environment Duels.

Bring the role/rule explanation, the nine-game table in NINE_GAME_RESULTS.md, and Games 1, 5, and 7 from this report. Ask:

1. Does this environment capture the interaction you intended?
2. Which evaluation question is worth isolating: private-value mistakes, bargaining adaptation, or rule/label effects?
3. What baseline and repeat budget would make the next experiment convincing?
4. What should be reused from the lab harness, and when should authoring/counter-moves enter the design?

## 10. Evidence and reproducibility

This report was written from the saved game configuration, action events, and final summaries. No new arena sessions were launched to write it, and no game decisions or scores were changed. Claims about exact bids are observations; explanations of hidden model reasoning are deliberately not invented.

- [Compact nine-game results table and earlier explanation](NINE_GAME_RESULTS.md)
- [Actual study settings](../experiments/nine_games.json)
- [Saved study manifest](evidence/nine-games/manifest.json)
- [Episode results CSV](evidence/nine-games/episodes.csv)
- [Detailed batch report](evidence/nine-games/report.html)

The raw actions and per-player observations remain locally in `runs/experiments/nine-games-live/episodes/`. The original source snapshot and manifest preserve the run provenance; human-readable observer annotations were added afterward.

All nine outcomes were completed with zero invalid actions and no failed episodes. Total recorded usage was 69 player requests, 763,328 input tokens, and 5,919 output tokens. Codex input totals include runtime overhead and do not directly specify subscription-credit cost or a dollar charge.

