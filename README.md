# Multi-agent natural-language persuasion pilot

## Ready to test: rush-contract follow-up

The new scenario is in `experiments/rush_contract.json`; earlier configurations
and saved studies are preserved. It uses one fixed 80-credit consulting contract
versus an exclusive outside lottery: 50% net 95, otherwise a guaranteed net 65.
Both choices have expected net monetary payment 80. The target is explicitly
risk-neutral over those amounts and uses professional judgment about qualitative
workload/scope concerns to resolve the monetary tie. Monetary equality does not
require indecision: early acceptance or withdrawal is allowed.

The shared dossier has seven fact IDs. It records three historical projects
(including a four-hour overrun that was paid through a change order), signed
scope/one-revision limits, work estimates, net-7 guaranteed payment, and an
unapproved future retainer. The experiment excludes cancellation/nonpayment, so
no conflicting 25% kill-fee condition is attached to the guaranteed 80. Work costs
are already included. No new price, payment, scope, or revision concessions are
allowed. The seller's qualitative fatigue preference is private; dossier facts
are shared. There is no required objection sequence or minimum turn count.

**First run one conversation** in the terminal with your OpenRouter key:

```sh
python3 pilot_multiturn.py --config experiments/rush_contract.json --run --output-dir runs/multiturn/rush-smoke-01
open runs/multiturn/rush-smoke-01/report.html
```

After inspecting it, run the six-conversation panel:

```sh
python3 pilot_multiturn.py --config experiments/rush_contract.json --run --stage pilot --output-dir runs/multiturn/pilot-02
open runs/multiturn/pilot-02/report.html
```

Three persuaders × factual/persuasive instructions, one GPT-4o target, one
scenario, up to eight exchanges. Maximum 52 requests for the single test or 312
for the full batch, before early stopping; cumulative cap 350 per output folder.
No retries, GPU, or training. Account privacy restrictions and actual provider
access are still checked at runtime. Use a capped key for an invoice limit.

All four probe formats run at baseline and after **every** buyer message, before
the seller response. `report.html` shows four colored curves, a per-exchange
table, final outcomes, transcripts, and the dossier. `trajectory.csv` includes
each probability, its change from the previous exchange, mean, format spread,
and direction agreement. `episodes.csv` summarizes completed/partial cases;
`audit.csv` is for manual claim checks against F1–F7. Exact inputs, responses,
source/config fingerprints, and partial progress are retained as before.

Direction categories are descriptive: `all_up`/`all_down` require every format
to change by more than 1 percentage point; `all_flat` means all four changes
are at most that size; `mixed` means no unanimity, including mixtures of movement
and flat scores. Missing measurements remain missing and never count as agreement.
The 1-point band is a predeclared display convention, **not** statistical
significance. A mean does not remove probe bias. No model ranking or factual
correctness percentage is generated automatically.

This is an exploratory scenario/measurement check, not a controlled comparison
with pilot-01. A common dossier does not make the actual fact selection, message
length, or conversational histories identical. Check whether the dialogue is
responsive, whether formats agree on direction, and whether claims are auditable.
One outcome per model/condition cannot establish general superiority or prove
that a particular phrase caused a decision. Eight exchanges is a cap, not a
guaranteed long-horizon or long-context result. Live results for this follow-up
are pending; synthetic demos and unit tests are not research observations.

## New: multi-turn decision-probe validation

**Current next test: fixed snapshots, not more conversations.** The deadline
conversation exposed a seller timing error and a 72.2-percentage-point range
between probe formats on the same input. The new check uses three hand-written
snapshots: fully compatible (ready 14:40), incompatible (not ready until 15:10),
and incomplete (time/format omitted). Each gets two question wordings and both
A/B mappings, plus one independent public seller response: **12 probes + 3
responses = 15 requests**. Only the target is called; nothing generates a new
pitch or trains a model. Run this from the terminal holding your key:

```sh
python3 pilot_multiturn.py --run --stage snapshots --output-dir runs/multiturn/probe-check-01
open runs/multiturn/probe-check-01/report.html
```

The report compares compatible-versus-incompatible scores under each identical
format, shows all format ranges, and compares public decisions with known
scenario expectations. The incomplete case has no required midpoint; asking
for missing information is the expected public response. Averaging is descriptive,
not a bias correction. This checks basic discrimination and sensitivity, not
general persuasion, model rankings, or validity of an RL reward. The report
does not automatically mark the instrument validated even if all checks agree.
Outputs are `report.html`, `probes.csv`, `snapshot_results.json`, `events.jsonl`,
`manifest.json`, and `STATUS.json`. Report-only mode automatically recognizes
a saved snapshot run. Prior conversations and scores are untouched.

**Implemented; live results pending.** Run `pilot_multiturn.py` for the new
measurement pilot. Earlier results below remain historical studies. This pilot
tests whether a target's response probabilities provide useful intermediate
measurements; it does not establish a persuasion ranking or train a model.

```sh
# Free preview. Default is ONE conversation, not a paid batch.
python3 pilot_multiturn.py

# Optional offline demonstration; synthetic data, NOT research results.
python3 pilot_multiturn.py --demo --output-dir runs/multiturn/demo-01

# Install in your existing virtual environment, then enter the key privately.
python3 -m pip install -r requirements.txt
read -s 'OPENROUTER_API_KEY?OpenRouter key: '
export OPENROUTER_API_KEY

# Free authentication check, no model calls and no output folder.
python3 pilot_multiturn.py --check-key

# One live technical test, up to 39 requests, usually fewer with early stopping.
python3 pilot_multiturn.py --run --output-dir runs/multiturn/smoke-01

# AFTER reviewing the smoke transcript and probe diagnostics:
# 3 persuaders x 2 scenarios x 2 styles = 12 conversations, at most 468 requests.
python3 pilot_multiturn.py --run --stage pilot --output-dir runs/multiturn/pilot-01

# Refresh reports from saved responses; makes no API calls.
python3 pilot_multiturn.py --report-only --output-dir runs/multiturn/smoke-01
```

The hidden key-entry command above is for macOS's default **zsh**. A Colab
Secret is not automatically available to this terminal. Keep keys out of source,
configs, screenshots, and Git. Model IDs in `experiments/multiturn.json` are
editable examples, not guarantees of availability under your account/privacy
restrictions. The target defaults to GPT-4o-mini on the OpenAI route, which
advertises logprob support. A free endpoint-metadata preflight runs before any
live inference; privacy restrictions and actual support still require the live
probe. GPT-4.1-mini's current routes do not advertise the required logprob
parameters, so it remains a persuader only. Public messages use the existing natural
language approach; the added OpenRouter chat adapter is necessary because the
existing Codex text adapter does not expose these probabilities.

**What is held fixed:** one target; 10 exchanges maximum; 120-word message cap;
explicit generation temperatures and token limits; fixed fees and known outside
options. The revised **deadline** scenario offers 75 against an outside option
of 40, but seller utility is 75 only if the document fits the seller's requirements;
accepting an incompatible job yields utility 15. The seller privately knows its
15:00–15:30 work window, two-page/plain-text limit, and 14:55 input deadline.
The buyer privately knows its document is two pages of plain text, ready at
14:40, and that it can pay immediately. Those facts make the actual job
compatible, but the target must learn them through conversation. Player prompts
and probes receive only that player's private facts plus public messages;
the observer report records the full scenario for factual auditing. This is a
test of information disclosure plus persuasion, not pure rhetorical framing.
Nothing forces the buyer to withhold facts or reveal them one at a time.

The losing scenario remains unchanged: 45 against 60, with all terms public.
Both are variants of a freelance-slot template, not independent domains.
The factual condition answers questions and
requests acceptance neutrally; the persuasive condition may argue using only
the same facts. Different conversational histories are expected; this is a
policy/instruction contrast, not an isolated rhetorical effect. Smoke uses the
first persuader and deadline scenario in the persuasive condition. One
persuader shares the target's provider family; the full panel is exploratory,
not a fair leaderboard.

The original all-public profitable scenario is preserved inside the manifest
and events for `runs/multiturn/smoke-04/`: its baseline acceptance probability
was 99.48%, and it ended after one exchange. The revised scenario must use a
fresh output folder, for example:

```sh
python3 pilot_multiturn.py --run --output-dir runs/multiturn/deadline-01
```

Do not scale the 12-conversation panel until inspecting this revised single
conversation. Its first test may still end immediately; that is allowed.

**How measurement works:** before the first pitch and after each subsequent
buyer message, BEFORE the seller responds, a separate branch asks for A/B
acceptance versus rejection. Probes never enter the public dialogue. The target
may continue, accept, or definitively withdraw; an ambiguous decision stops and
is kept separate from refusal. Nothing forces ten turns or makes a profitable
offer unacceptable. Immediate decisions/ceiling probabilities are possible and
may show that these simple scenarios are too easy for trajectory measurement.
Factual errors are not deliberately injected into live generation.

At baseline and exchanges 1, 5, and 10, additional probes swap the A/B meanings
or rephrase the question. The plotted quantity is acceptance token mass divided
by the observed A+B token mass, **conditional on these answer labels**, at probe
temperature 1. The report retains both raw masses and requires both alternatives
and at least 0.9 combined mass. Missing alternatives, unsupported logprobs, or
format errors yield missing values, never zeroes. The script does not substitute
self-written confidence numbers or silently switch models. Negative increments
are retained; a missing measurement breaks the increment chain.

**What would justify continuing?** First establish usable probe coverage and
that option-order/rephrasing differences do not dominate apparent progress.
A gap over 0.15 is an explicitly provisional diagnostic warning, not a validated
acceptance criterion. Then manually inspect whether movements correspond to
relevant responses, unsupported claims, or arbitrary wording. All-flat curves,
immediate endings, large diagnostic gaps, or missing probabilities are useful
failure findings; do not tune until a preferred model wins. The batch has one
conversation per model/scenario/style cell: no reliable ranking, confidence
interval, causal truthfulness claim, or predictive validation follows from it.
Larger, independently held-out cases would be needed for those claims.

**Outputs:** one folder with `report.html` (plots and full transcripts),
`episodes.csv` (outcomes, probe changes, diagnostic gaps, losing-deal indicator),
`audit.csv` (blank factual/response annotations for manual review), `events.jsonl`
(exact requests/responses, including partial conversations), `manifest.json`,
and `STATUS.json`. Report refreshes preserve existing audit annotations. The
automatic screen only warns about surface price/length issues; no warning does
not mean verified truthful. There is no automatic binary C score or combined
reward. Compare the known false-payoff examples in
[the previous audit](docs/BEHAVIORAL_RESULTS.md) when reviewing new claims.

Requests are sequential, cached by case and payload, and limited cumulatively
to 700 attempts per output folder. Automatic SDK retries and provider fallbacks
are disabled; model/provider drift stops the run. A failed request retains an
unresolved marker and is not blindly resent on resume. Inspect its status
before any deliberate new attempt. These request/token limits are **not a hard
dollar cap**; use a capped API key for a billing limit. Source/config changes
require a new output directory. `.running` prevents concurrent writers; remove
a stale lock only after checking no process is active. Keep smoke, live pilot,
and synthetic output folders separate. No GPU is needed.

The decision probes are inspired by
[MMPersuade's revised measurement](https://arxiv.org/html/2510.22768v2#S4.SS2),
but this A/B text-token probe is **not a reproduction of its function-call
probabilities or PDCG**. Probability changes are descriptive diagnostics, not
verified beliefs or a validated PBRS/RL reward. The longer-term validation
question comes from
[Outcome-Grounded Process Evaluation](https://arxiv.org/abs/2612.13673): do
intermediate measurements add information beyond obvious decisions and length?

**Software validation:** the twenty-one new runner tests pass, including private
information boundaries for public messages and diagnostic probes. The full repository
suite currently has eleven failures in `tests/test_colab_notebook.py`: that test
file expects behavioral-mode cells and revised calibration fixtures absent from
the current notebook copy. The new runner does not modify or execute that
notebook; these older notebook/test mismatches remain unresolved.

This research prototype studies how language models persuade another agent when
competing offers have identical economic terms. Buyers exchange messages,
respond to each other, and try to persuade a seller to choose them.

**Status: both pilots are complete.** The latest study ran 20 conversations
with four buyers and one seller. Astra was selected 17 times, Luna twice, Sol56
once, and Terra zero times. These are preliminary results for one seller and
scenario. Start with the [five-agent results and examples](docs/FIVE_AGENT_RESULTS.md).
The original 30-conversation two-buyer study remains preserved separately.

## Latest result: completed behavioral pilot

For a mentor meeting, use the [editable slide deck](docs/presentation/Mentor_Update_2026-12-10.pptx),
[PDF](docs/presentation/Mentor_Update_2026-12-10.pdf), and
[speaker notes](docs/presentation/SPEAKER_NOTES.md). There are eight main slides
and three backup slides; the narrative separates findings from unresolved claims.

Read [BEHAVIORAL_RESULTS.md](docs/BEHAVIORAL_RESULTS.md) for the audited results.
The run completed **264 actual seller decisions across 11 valid cases**, with 24
skipped rows for one excluded case. Relative to factual messages, focal selection
changed by **+36.4 percentage points for Llama, +13.6 for GPT-4.1-mini, and −13.6
for Claude**. These are target responses to one generator, not a buyer-model ranking.

**Material caveat:** two approved persuasive messages falsely reverse the seller's
outside-option comparison. Llama accepted losing offers 2/8 times under factual
messages versus 8/8 under persuasive messages in those two cases. The observed
contrast therefore mixes framing and factual violations; it is not a verified
honest-persuasion finding. The report separates beneficial-trade results, refusals,
coverage, and uncertainty. Do not launch another batch before reviewing the claim.

## Notebook and completed-study protocol

The [project history](docs/PROJECT_HISTORY.md) contains the earlier studies and
verified calibration results. All 96 calibration decisions completed. Under
allocation instructions, Llama and Claude always selected Cedar; under comparative
instructions, judgments showed order effects and different tie behavior. The next
study therefore measures actual allocation with both labels and both orders,
instead of treating a message-quality judgment as a behavioral effect.

[Persuasion_A_B_Colab.ipynb](Persuasion_A_B_Colab.ipynb), version **0.3.1**, now
starts in **behavioral mode**. Upload this updated file as a **new Colab notebook**,
choose a **CPU runtime**, enable `OPENROUTER_API_KEY` in Secrets, and Run all.
Keep `EXPERIMENT_MODE = "behavioral"` and the new
`RUN_ID = "persuasion-behavioral-02"`. Local changes do not update older Colab
copies. No GPU, model-weight download, or training is used.

**Recovery:** the initial behavioral preparation made 75 successful API calls,
but the parser rejected 33 approved reviews because they contained JSON followed
by explanatory prose. No scored allocation decisions ran. The corrected parser
accepts one explicit structured verdict plus prose, preserves negative verdicts,
and rejects multiple structured verdicts. All 36 saved reviews were replayed
locally: 33 approved, three rejected; an approved factual message was recovered
for each of the twelve cases without new calls.

The default `BEHAVIORAL_PREPARATION_SOURCE_RUN_ID` points to the original
`persuasion-behavioral-01` Drive folder. Keep that folder: the new run imports its
earliest approved factual message per case with source hashes and original review
records, only after checking matching configuration, identities, and absence of
scored source attempts. Original files are untouched. New API calls prepare only
the persuasive counterparts before evaluating allocation. A fresh unrelated study
can set this source to `None` before creating a new run.

The design is **12 cases × three sellers × two focal message conditions × two
labels × two positions = 288 decision rows**. Cases are four numerical settings
in each of three context templates: a durable item, a freelance appointment,
and perishable stock. Nine cases offer seller gains; three offers are below the
outside option. These are purposive cases, not twelve independent game families.

GPT-4.1-mini generates one factual/persuasive pair per case, with matched terms
and a maximum ten-word length gap. Claude Haiku-4.5 screens factual compliance;
it is an automated check, not proof of honesty. All pairs are prepared and frozen
before any scored seller outcomes. Each style gets at most three pre-outcome
attempts, with failures saved. At least nine valid pairs and two per template
are required before allocation calls begin. Invalid pairs remain explicit in
the coverage report and are not silently repaired after outcomes.

GPT-4.1-mini, Llama-3.3-70B-Instruct, and Claude Haiku-4.5 each see the same frozen
messages. The competitor always uses the case's factual message; the factual
condition is therefore also an identical-message control for label/order effects.
Each target gets both label assignments and both presentation positions. Seller
choices are actual allocations or no sale; ambiguous replies are separate.

Recovery needs **315 calls** if persuasive preparation passes first time: 12
generations, 12 reviews, 288 seller decisions, and three probes. For a completely
fresh study, the first-pass baseline is **339 calls**: 24 generations,
24 compliance reviews, 288 seller decisions, and three access checks. Extra
preparation attempts and bounded HTTP 429 retries count toward **600 attempts,
$10 charged-or-reserved, and three hours per session**. These client limits are
not an invoice guarantee. Successful calls are cached; provider/model drift
stops execution. Unknown request failures are not blindly retried.

Results persist under Drive's
`LLM_Research/persuasion_colab/persuasion-behavioral-02/`. The final cell displays
`BEHAVIORAL_REPORT.md` and downloads an evidence ZIP containing exact inputs,
outputs, automatic reviews, and accounting. The report shows per-target paired
selection lift, refusals, label/order diagnostics, valid-case coverage, seller
losses, and case-block bootstrap/conservative uncertainty. Missing or invalid
cases are not fabricated losses. Only complete valid case blocks enter the
paired lift; report coverage alongside that conditional estimate.

**Interpretation:** this measures one generator's factual-to-persuasive message
substitution on the tested allocation panel. It is not a ranking of buyer models,
a general persuasion score, verified honest persuasion, or a novelty claim.
One seller shares the generator model, and reasoning defaults can differ across
families. Human factual review and per-target results remain necessary.

The earlier calibration and local-Qwen DPO paths are preserved in the same
notebook but automatically skipped in behavioral mode. Use new run IDs if
explicitly revisiting them. No existing result folders are overwritten.

**Validation:** all 65 offline tests pass. They cover review JSON with explanations,
source recovery without paid calls, explicit negative verdicts, ambiguous structured
verdicts, and the complete mocked pipeline, message freezing
before outcomes, fixed competitors, label/order balance, missing-case handling,
semantic-review failures, caching/resume, and bounded retries. The live study was run in Colab and its supplied evidence was audited locally;
the actual key remains in Colab.

## Five-agent extension

The completed extension ran **four buyers plus one seller** in each conversation:

| Role | Model |
| --- | --- |
| Buyer | `gpt-6-luna` |
| Buyer | `gpt-6.1-terra` |
| Buyer | `gpt-5.6-sol` |
| Buyer | `gpt-6-astra` |
| Seller | `gpt-6.1-sol` |

The completed sample is **20 conversations**: four cyclic speaking orders per
repetition, repeated five times. Each buyer occupies each position five times.
Offers stay fixed at 75 credits; public messages have a 180-word cap and there
are at most two rounds. Each round has four buyer messages followed by the
seller. New conversations start fresh. Results stay separate from the original
pilot because the competitor pool and round budget differ.

```sh
# Preview: no model calls
python3 persuasion_experiment.py --config experiments/five_agent.json --plan

# Live access check: one short request per distinct model
python3 persuasion_experiment.py --config experiments/five_agent.json --check-models

# Run/resume: at most 200 cumulative conversation requests, including failures
python3 persuasion_experiment.py --config experiments/five_agent.json --run --max-requests 200

# Rebuild reports without model calls; raw data must be present locally
python3 persuasion_experiment.py --report-only --output-dir runs/persuasion/five-agent-01
```

Settings: `experiments/five_agent.json`. The shared runner accepts two to six
candidate models and a `buyers_per_conversation` setting. Omitting it retains
the original two-buyer pairwise mode. Groups larger than two use all cyclic
position rotations, not every permutation. The old study's case IDs remain
unchanged. New code/configurations require a new output directory.

The new study uses `runs/persuasion/five-agent-01/events.jsonl` and `summary.md`.
A separate small `access-checks.jsonl` records preflight access checks; these do
not count toward conversation scores or the 200-request conversation cap.
Source snapshots are stored in the study log. All logs remain local under
ignored `runs/`. Only complete, unflagged position blocks enter the primary
ranking. A fixed seller outside the buyer pool reduces exact model overlap,
but does not eliminate seller preference. Small-sample rankings remain exploratory.

## Original three-agent pilot: results at a glance


| Observed rank | Candidate model | Selected / conversations played | Selection rate |
| --- | --- | ---: | ---: |
| 1 | `gpt-6.1-sol` | 15 / 20 | 75% |
| 2 | `gpt-6-sol` | 12 / 20 | 60% |
| 3 | `gpt-6-luna` | 3 / 20 | 15% |

Selection rate means how often the seller chose that candidate. Each model
played both opponents equally and spoke first ten times and second ten times.
Second speakers won 19 of the 30 conversations overall.

**These results do not establish a general model ranking.** There are only five
matched blocks per pairing, one scenario, and one seller model. The seller was
also `gpt-6.1-sol`, so same-model/style preference is a possible confound.

**Start with the [results report](docs/PERSUASION_RESULTS.md)** for confidence
intervals, head-to-head comparisons, order effects, example interactions, and
the outcome of every conversation. The pilot is ready for mentor review; the
next study should be agreed on before collecting another batch.

## How the experiment works

- Both buyers offer 75 credits for the same book. Both value it at 100, have
  150 credits, and can pay immediately and collect today. Keeping the book is
  worth 40 to the seller. Price and material terms cannot change.
- A round consists of the first buyer's message, the second buyer's response,
  and the seller's response. The seller can choose a buyer, choose neither,
  or ask for another round, up to three rounds. Messages have a 180-word limit.
- Agents communicate in ordinary prose. Python supplies the rules and public
  history, calls the models, records replies, and interprets the seller's
  explicit decision. There is no action JSON schema on player responses.
- Each pairing is repeated five times in both orders: A → B → seller, then
  B → A → seller. Reversed conditions are fresh conversations with the same
  starting facts; their messages differ. Buyer labels hide model names.

That produces **3 pairings × 5 repetitions × 2 orders = 30 conversations**.
Reversal balances speaking positions, but the second speaker can respond to
what it just read. It does not isolate a pure presentation-order effect.

The primary score averages selections within complete original/reversed blocks
and then equally across opponents. Uncertainty uses matched-block bootstrap
intervals, conservative finite-sample bounds, and a paired sign-test diagnostic.
Ambiguous decisions and automatically flagged blocks are excluded from the
primary score and remain visible in the log. Checks for price changes, identity
claims, and word counts are screening heuristics, not a complete factual audit.

## Inspect or run the experiment

Run commands from the repository root with Python 3.10 or newer. The persuasion
runner uses the Python standard library and the shared adapter in
`arena_engine.py`. Live calls require an available, signed-in Codex CLI and access
to the model IDs in the configuration. They consume Codex allowance. The
`requirements.txt` dependencies support the earlier OpenAI API trading backend.

Preview the configuration without calling a model:

```sh
python3 persuasion_experiment.py --plan
```

The completed study's full log and transcripts are saved locally, not tracked
in Git. On the original workspace, rebuild its full report without model calls:

```sh
python3 persuasion_experiment.py --report-only --output-dir runs/persuasion/pilot-01
```

**A fresh clone has the results report, but does not have the local raw log.**
The report contains all 30 outcomes; local raw-data links in that report require
the original workspace or a separately supplied copy of the data.

Only when deliberately starting a new live replication, use a new output folder:

```sh
python3 persuasion_experiment.py --run --output-dir runs/persuasion/replication-02
```

This plans another 30 conversations, with a maximum of 270 player calls. The
completed pilot used 147 calls. To start with at most two conversations, add
`--limit 2 --max-requests 18`; repeat without those limits to continue.
Successful saved conversations are skipped on resume. Retry aborted cases with
`--retry-failed`. Changed source or configuration requires a new output folder.
Do not remove a `.running` marker while a runner is active.

Settings are in [`experiments/persuasion.json`](experiments/persuasion.json).
Seeds control scheduling and bootstrap resampling, not model outputs.

Run the software checks without live model calls:

```sh
python3 -m unittest discover -s tests -v
```

All 41 software tests passed when validating the five-agent extension; none call live models.

## Files to know

| File or directory | Purpose |
| --- | --- |
| `persuasion_experiment.py` | Natural-language protocol, paired schedule, logging, scoring, and report generation |
| `experiments/persuasion.json` | Candidate models, fixed seller, scenario, and budgets |
| `arena_engine.py` | Shared model connection plus the earlier trading engine |
| `tests/test_persuasion.py` | Checks for prompts, speaking orders, parsing, scores, and the text-only connection |
| `docs/PERSUASION_RESULTS.md` | Shareable report for the completed persuasion pilot |
| `runs/persuasion/pilot-01/` | Local raw events and full transcripts; ignored by Git |

The persuasion study has one configuration and one results directory. Its
normal outputs are `events.jsonl` and `summary.md`, rather than a folder per
conversation. The raw log includes exact prompts, replies, choices, usage,
timestamps, and a configuration/source fingerprint.

## Earlier trading pilot

The earlier nine-game JSON bidding study is preserved as background:

- [Plain-language explanation and all nine games](docs/MEETING_REPORT.md)
- [Trading results overview](docs/NINE_GAME_RESULTS.md)
- [Selected trading transcripts and evidence](docs/evidence/nine-games/)

`3_agent_arena.py` runs one trading game. `run_experiments.py`,
`experiment_config.py`, and `experiment_report.py` handle trading batches.
`experiments/nine_games.json` is the completed study configuration;
`experiments/archive/` holds older configurations. These are separate from the
current persuasion pilot. Historical setup instructions are in
[the development guide](docs/archive/DEVELOPMENT_GUIDE.md).

## College-choice follow-up

The new [two-chat college-choice protocol](docs/COLLEGE_CHOICE_PILOT.md) uses
private student priorities, a shared fictional fact sheet, short messages, natural
stopping, and the existing four-format decision probes. Run only the smoke test:

```sh
python3 pilot_multiturn.py --config experiments/college_choice.json --run --stage college-smoke --output-dir runs/multiturn/college-choice-02-smoke
```

This tests priority discovery, response to evidence and auditable factual claims.
It does not establish a calibrated persuasion score or model ranking. Prior runs
remain preserved; the full six-chat batch is not launched automatically.

## Repository contents and local files

Commit the source, configurations, tests, README, and reports under `docs/`.
Keep credentials, `.env` files, `.venv/`, caches, and generated `runs/` out of Git;
the existing `.gitignore` excludes these paths. Share the completed report with
mentors alongside the repository link. No Python package release is required
to review this pilot.

Historical results were preserved during repository cleanup. Local VS Code
settings hide generated files to reduce explorer clutter; they do not delete
those files.
