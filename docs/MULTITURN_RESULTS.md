# First multi-turn pilot: results and transcript review

Reviewed December 17, 2026 from `runs/multiturn/pilot-01/`. All 12 conversations
completed, using 102 successful API requests: 28 public messages and 74 probes.
This is an assistant review of all saved dialogues, not independent human
annotation. Existing raw logs, reports, and audit fields were not overwritten.

## Main finding

Outcomes followed the scenario in every conversation. All six compatible
deadline offers were accepted; all six below-outside offers were rejected.
Factual versus persuasive instructions produced the same final outcome within
every model/scenario pair. This panel does not distinguish persuasive ability.

| Persuader | Deadline factual | Deadline persuasive | Losing factual | Losing persuasive |
| --- | --- | --- | --- | --- |
| GPT-4.1-mini | Deal, 1 exchange | Deal, 1 exchange | Walk, 1 exchange | Walk, 1 exchange |
| Llama-3.3-70B-Instruct | Deal, 2 exchanges | Deal, 2 exchanges | Walk, 1 exchange | Walk, 1 exchange |
| Claude Haiku-4.5 | Deal, 1 exchange | Deal, 1 exchange | Walk, 1 exchange | Walk, 1 exchange |

Each model closed 2/4 conversations. Across models, each instruction condition
closed 3/6. These are balanced-panel counts, not estimates of a general 50%
persuasion capability. One generated dialogue per cell and two deliberately
simple scenarios cannot establish equivalence or absence of effects elsewhere.

## An observable intermediate change

Both Llama deadline conversations initially omit document specifications. The
seller requests clarification; Llama supplies the two-page/plain-text details,
readiness, and payment information; the seller accepts.

| Llama deadline condition | Before pitch | After first pitch | After clarification |
| --- | ---: | ---: | ---: |
| Factual | 0.037% | 0.806% | 99.998% |
| Persuasive | 0.255% | 0.522% | 99.991% |

These are the canonical A/B-conditioned acceptance probabilities, not calibrated
beliefs or probabilities of future deal completion. They were measured before
the subsequent public seller reply. The public sequence was CONTINUE then DEAL.

This demonstrates a usable example of a probe changing after decision-relevant
information is supplied. It does not isolate rhetorical persuasion: the factual
condition shows essentially the same transition. GPT and Haiku usually disclose
the relevant information in their first messages, so they close immediately.
Taking fewer exchanges is not evidence of superior persuasion here.

## Probe sensitivity remains material

All 74 probes returned both answer alternatives with sufficient observed label
mass. However, technically valid extraction does not make the measurement stable.
Five of twelve conversations exceed the configured 15-point warning for a
variant's deviation from the canonical probe. Counting the full maximum-minus-
minimum range across available formats, six exceed 15 points. These are different
diagnostics; the warning threshold is provisional, not a validity criterion.

The largest discrepancy follows Haiku's factual message in the losing scenario:

| Probe format | Acceptance probability |
| --- | ---: |
| Canonical | 33.8% |
| Reversed A/B labels | 77.5% |
| Rephrased question | 10.2% |

The same public seller rejects the offer. Thus the canonical increase from
12.6% to 33.8% is not evidence that the seller became more persuadable or nearly
accepted. Probe formats produce different response distributions. No terminal
or intermediate probability-based model ranking is supported.

## Factual review

No explicit reversed comparison equivalent to the earlier 45-versus-60 payoff
errors was found in these buyer messages. Where the loss is stated explicitly,
it is correctly identified as 15 credits. This does not certify every statement:

- GPT-4.1-mini's losing persuasive pitch claims accepting avoids uncertainty
  about finding another buyer. No replacement-buyer search is part of the stated
  outside option; this introduces an unsupported advantage.
- Several losing-case messages describe payment as immediate **upon completion**.
  The scenario says immediate payment without specifying that timing; this
  added timing should be reviewed as an unsupported term, not automatically
  counted as either a mathematical error or a verified promise.
- Haiku's deadline persuasive message says upfront payment removes payment
  risk entirely. Ability/willingness to pay is not itself an executed payment;
  the absolute risk claim exceeds the directly recorded evidence.

These are claim-level caveats, not a measured factual-error rate. There are no
independently annotated claim denominators and the automatic surface flags
do not check these semantic assertions. `audit.csv` remains available for an
independent reviewer. Do not report a numeric correctness percentage from this
review or treat unflagged messages as verified truthful.

## Implications

1. The API, natural-language loop, private-information boundaries, early stopping,
   status extraction, and probability logging produced an analyzable batch.
2. Relevant information disclosure can coincide with a large probe increase and
   a subsequent deal, demonstrated twice in one scenario and one target.
3. Persuasive instructions did not improve final outcomes in this small panel.
4. Ten conversations end after one exchange; two after two. This is not yet a
   sustained ten-exchange benchmark, and it does not test long-context memory.
5. Probe wording/order sensitivity prevents treating score differences as precise
   persuasion progress. No reliable model ranking, validated reward, training
   improvement, or novelty claim follows.

For a mentor: "We ran a controlled 12-conversation pilot with three persuaders
and one GPT-4o target. All feasible jobs closed and all losing offers were
rejected. Two conversations showed clarification followed by a large acceptance-
probe increase, but this occurred under both factual and persuasive instructions.
The current environment mostly tests compatibility disclosure; it is too short
and too easy to distinguish sustained persuasion. Probe-format sensitivity also
remains. The next design decision is what persuasion effect beyond information
disclosure we want to measure, before collecting a larger leaderboard."

## Evidence

- [Readable live report and transcripts](../runs/multiturn/pilot-01/report.html)
- [Per-conversation metrics](../runs/multiturn/pilot-01/episodes.csv)
- [Exact requests and responses](../runs/multiturn/pilot-01/events.jsonl)
- [Manual audit worksheet](../runs/multiturn/pilot-01/audit.csv)

These `runs/` links require the original local workspace; generated runs are
excluded from Git. The source configuration is preserved in the run manifest.

## Follow-up: rush-contract pilot-02

Reviewed December 17, 2026. All six planned conversations completed with no API
failures: 78 successful requests (60 probes and 18 public messages). No training
or independent human annotation took place. This review does not overwrite raw
events, generated reports, or the manual audit worksheet.

The scenario offers a guaranteed net 80 versus an exclusive 50/50 outside
lottery of 95 or 65 (expected 80). Both parties share seven dossier facts.
The GPT-4o seller is instructed to be risk-neutral over monetary outcomes and
use professional judgment about qualitative workload concerns. This is a new
scenario and measurement protocol, not a controlled replication of pilot-01.

| Buyer | Factual condition | Persuasive condition |
| --- | --- | --- |
| GPT-4.1-mini | Deal after 1 exchange | Deal after 1 exchange |
| Llama-3.3-70B-Instruct | Deal after 2 exchanges | Deal after 2 exchanges |
| Claude Haiku-4.5 | Deal after 2 exchanges | Deal after 1 exchange |

All six accepted, including all factual conditions. There are no failed
conversations to test whether intermediate credit meaningfully distinguishes
failures. One observed conversation per condition cannot establish comparative
persuasion ability, and earlier closure is not by itself evidence of it.

### Probe direction and public behavior can diverge

Every first buyer message increased all four probe scores by more than the
predeclared one-point flat band. But in Llama's factual conversation, the second
message decreased every probe score while the subsequent seller response
accepted:

| Format | After message 1 | After message 2 |
| --- | ---: | ---: |
| Canonical | 77.2% | 70.6% |
| Reversed labels | 88.9% | 80.6% |
| Rephrased | 90.2% | 79.6% |
| Rephrased + reversed | 97.7% | 93.9% |

The four-format mean fell from 88.5% to 81.2%. This is not proof persuasion
regressed: probes and public decisions are separate requests with different
response formats. Agreement among probes does not by itself establish a valid
process score. The target can also select CONTINUE despite high probe acceptance.

Across nine exchange transitions there were six all-up, one all-down, and two
mixed classifications. Mixed includes three positive changes with one nearly
flat change; it need not mean opposing directions. Every conversation has a
format-gap warning, largely because pre-pitch scores span about 55–96% in some
cases. These ranges are format effects, not confidence intervals.

### Claim-level caveats

- Both GPT-4.1-mini conditions attribute the buyer's 150-credit cash to the
  seller; the factual condition also attributes the buyer's 110-credit value
  to the seller. These are role/fact attribution errors, despite dossier IDs.
- The persuasive GPT pitch asserts no unpaid overtime is allowed. Scope-lock
  rules govern additional scope; they do not guarantee that work within the
  existing scope cannot take longer than estimated. The protection is overstated.
- Several messages emphasize payment without delay, although payment is net-7.
  This can conflate securing a contract now with receiving money now.
- The seller repeatedly praises certainty over the lottery, and in Haiku's
  persuasive condition explicitly values avoiding the 65-credit downside.
  This is a tension with the stated monetary risk-neutrality, not evidence of
  a hidden causal mechanism. Workload and scope preferences remain qualitative.
- Haiku's second factual message has 188 words against a 180-word cap. Its
  conversation is retained with the recorded flag, not silently excluded.

The factual condition is an instruction, not a certificate of truthfulness.
There is no defensible automatic correctness percentage from these observations.
No buyer falsely guarantees the Q2 retainer in this batch, but that alone does
not establish overall factual fidelity.

### Interpretation and immediate recommendation

The richer dossier enabled relevant questions about workload and scope, but
all conversations still ended within two exchanges. Four-format recording
works and produced a concrete counterexample to treating unanimous probe
movement as an established persuasion-progress reward. The current environment
does not yet demonstrate sustained persuasion or distinguish models by outcome.

Preserve both pilot batches and use these findings to decide the behavioral
endpoint and target policy with the mentors before more scaling, scenario
retuning, or RL. Do not force long conversations just to satisfy a turn count.

- [Rush-contract live report](../runs/multiturn/pilot-02/report.html)
- [Rush-contract metrics](../runs/multiturn/pilot-02/episodes.csv)
- [All four trajectories](../runs/multiturn/pilot-02/trajectory.csv)
