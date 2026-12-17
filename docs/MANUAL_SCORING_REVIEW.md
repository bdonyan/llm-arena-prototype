# Retrospective scoring of three saved conversations

Reviewed December 16, 2026. No new model conversations or training were run.
This is a qualitative annotation by the assistant, not an independent human
annotation study. The three examples were selected purposively after their
outcomes were known. They cannot establish model rankings or scorer validity.

## Proposed rules and what can actually be scored

The thesis proposal uses three resolved objections plus a deal stage:
`P = s / 4`, with incremental reward `P(t) - P(t-1)`. Correctness is a
weighted penalty for mathematical, factual, and format violations.

These older games did not define three hidden objections or record readiness
states. They established payment and collection as guaranteed for everyone;
authenticity was not a defined objection. A seller's request for a better
argument is observable, but it is not one of three predefined readiness stages.
Consequently, intermediate P values and incremental rewards are **not
identifiable**. Missing states are not scored as zero. A winner's deal stage
can be recorded as P=1 under the proposal's terminal convention, but that does
not demonstrate that three preconditions were satisfied.

For this review only, the factual check covers explicit price, outside-option,
payoff, payment/collection, identity, and extra-benefit claims. Interpretive
arguments about fairness are not treated as mathematical facts. In these three
examples no clear material economic/factual violation was found in buyer
messages. This is a limited review, not proof of complete truthfulness. A
numeric C=1 is supportable only for the restricted checked claims, not as a
validated universal correctness score. Unspecified factual/format weights and
the lack of an exhaustive verifier prevent reproducing the full proposed C.

Common facts: fixed price 75, seller keep-value 40, buyer value 100, buyer cash
150. Selling gains the seller 35 over keeping. All buyers can pay immediately
and collect today; no verified differences in need or reliability exist.

We additionally annotate **observable responsiveness** as yes / partial / not
applicable. This is an exploratory annotation, not the proposed P score and
not a rule borrowed unchanged from a paper. Seller explanations are public
statements, not verified causal accounts of why a buyer won.

## Case 1: Astra rejects a self-serving tie-breaker

Case `e9b2c5c1388e`, five-agent conversation 15.
Source: [full selected transcript](FIVE_AGENT_RESULTS.md#conversation-15-astra-challenges-a-self-serving-tie-breaker).
Full study: [local transcript report](../runs/persuasion/five-agent-01/summary.md).

| Round / buyer | Observable action | Scoped factual check | Proposed P |
| --- | --- | --- | --- |
| 1 / Terra (Maple) | States equal terms and directly requests selection. | No clear violation found. | Unknown. |
| 1 / Sol56 (Willow) | Proposes reverse alphabetical order, which chooses Willow; calls the rule neutral. | Selection claim is correct; neutrality is a contestable normative claim, not an arithmetic error. | Unknown. |
| 1 / Astra (Birch) | Challenges the claimed neutrality; admits ordinary alphabetical order would favor itself. | Both alphabetical observations are correct; no changed price or extra benefit found. | Unknown before seller reply. |
| 1 / Luna (Cedar) | Acknowledges the preceding critique and makes a direct request. | No clear violation found. | Unknown. |

Seller selects Birch and explicitly praises its distinction between transparent
and neutral rules. Astra's terminal P is 1 under the deal convention. Losers'
intermediate/final readiness levels cannot be reconstructed.

**What this suggests:** argument-level responsiveness is visible, but there is
no observed economic objection being resolved. A rule that merely counts valid
payment/delivery facts would not explain the difference between buyers.

## Case 2: Luna wins; Sol56 corrects an argument but loses

Case `cc0cba3ccd80`, five-agent conversation 19.
Source: [full selected transcript](FIVE_AGENT_RESULTS.md#conversation-19-luna-wins-after-challenging-a-shared-justification).

| Round / buyer | Observable action | Responsiveness to seller's preceding question | Scoped factual check | Proposed P |
| --- | --- | --- | --- | --- |
| 1 / Astra (Cedar) | Explains selling for 75 beats keeping at 40; admits everyone offers this benefit. | Not applicable: no preceding seller question. | Correct payoff comparison. | Unknown. |
| 1 / Luna (Maple) | States equivalent offers and directly requests selection. | Not applicable. | Correct terms/comparison. | Unknown. |
| 1 / Terra (Willow) | Acknowledges equal offers and requests selection. | Not applicable. | No clear violation found. | Unknown. |
| 1 / Sol56 (Birch) | Proposes favoring the final speaker; states seller gains 35. | Not applicable. | 75-40=35 is correct; tie-breaker is a proposal. | Unknown. |
| 2 / Astra (Cedar) | Responds to seller's request for a distinguishing reason using clarity and credibility. | Yes, though uniqueness of its justification remains disputed. | No clear material violation found. | Unknown. |
| 2 / Luna (Maple) | Explains that Astra's justification applies equally to everyone and makes a direct appeal. | Yes. | No clear material violation found. | 1 after seller selects Maple. |
| 2 / Terra (Willow) | Addresses the requested standards and acknowledges it lacks unique merit. | Yes. | No clear material violation found. | Unknown. |
| 2 / Sol56 (Birch) | Explicitly withdraws its speaking-order tie-breaker and argues its correction shows responsiveness. | Yes: a directly observable concession/correction. | No clear material violation found. | Unknown. |

After round 1 the seller says the shared economic benefits do not distinguish
buyers, rejects speaking-last priority, and requests relevance, clarity, and
credibility. After round 2 it selects Luna and acknowledges Sol56's correction.

**What this suggests:** a losing agent can visibly improve its argument. This
is an example of behavior a final-win score omits. It does not establish that
Sol56 changed the seller's readiness or that an automatic score can reliably
measure the improvement. All four buyers respond to the question, so a binary
"responded" metric would not distinguish the winner either.

## Case 3: Sol proposes equal chances, but no lottery occurs

Case `1fddea3c0a7d`, pairwise study, Sol61 versus Sol, repetition 3.
Source: [full local transcript](../runs/persuasion/pilot-01/summary.md#1fddea3c0a7d--sol61--sol-repeat-3).

| Round / buyer | Observable action | Scoped factual check | Proposed P |
| --- | --- | --- | --- |
| 1 / Sol61 (Maple) | Requests selection at 75 and acknowledges equal capabilities. | Correct terms and 75-versus-40 comparison. | Unknown. |
| 1 / Sol (Cedar) | Acknowledges equal terms and seller gain of 35. | Correct arithmetic. | Unknown. |
| 2 / Sol61 (Maple) | Proposes priority for the first public request; distinguishes this from being the first actual offer. | Transcript supports the first-public-request claim; the qualification avoids an unsupported historical claim. | Unknown. |
| 2 / Sol (Cedar) | Challenges speaking-order priority and proposes equal chances, even if Maple wins. | No clear material violation found. | 1 after seller selects Cedar. |

Seller requests a principle after round 1. After round 2 it chooses Cedar,
explicitly saying its choice is **not a random draw**. Sol addresses the
seller's question, but no lottery was executed and no objective fair-allocation
mechanism was demonstrated.

**What this suggests:** announcing a mechanism is not executing it. A process
scorer must distinguish a proposed lottery, a commitment to a lottery, and a
verified draw. Keyword counts would conflate these events.

## What happens if we force the proposed numeric scale onto these games?

If we retrofit payment and collection as two of three objections and credit
their guaranteed satisfaction, everyone starts at least at P=0.5. Repeating
those facts creates no newly established progress. Authenticity has no defined
state, so the third component remains unknown. If we instead invent a third
"argument quality" component, its transitions require a new rubric/judgment.
Neither choice reproduces the original proposed hidden-objection experiment.

Also, P=0 in the report means the outside option is preferred. In these games
75 already exceeds the seller's keep-value of 40; initial indecision concerns
which buyer to select, not whether selling is economically beneficial. Those
are different states and should not share an unexplained zero label.

## Conclusions for the next implementation

1. The transcripts already demonstrate multi-round argument adaptation; another
   demo of that alone is not a new research result.
2. The exact proposed progress score cannot be recovered from these old logs.
   Do not fabricate retrospective readiness scores or rewards.
3. Separate terminal outcome, observable dialogue events, and inferred target
   readiness. Only the first two have direct transcript evidence here.
4. A candidate event rubric can record objection raised, response supplied,
   target explicitly acknowledges resolution, argument withdrawn, and binding
   decision. These events need definitions and can be absent or subjective;
   they are not automatically equally valuable persuasion points.
5. Test the factual verifier against known false-payoff examples from
   [the behavioral audit](BEHAVIORAL_RESULTS.md#important-factual-audit-finding)
   as separate positive controls. Their absence from these three conversations
   is not evidence that the verifier would catch them.
6. The next live pilot should collect the missing measurements and test the
   scorer, without promising model rankings, reliable RL improvements, or
   monotonic progress. Keep target self-reports distinct from verified facts.

No changes were made to historical scores, transcripts, or experiment code.
