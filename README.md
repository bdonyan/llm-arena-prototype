# Multi-agent natural-language persuasion pilot

This research prototype studies how language models persuade another agent when
competing offers have identical economic terms. Buyers exchange messages,
respond to each other, and try to persuade a seller to choose them.

**Status: both pilots are complete.** The latest study ran 20 conversations
with four buyers and one seller. Astra was selected 17 times, Luna twice, Sol56
once, and Terra zero times. These are preliminary results for one seller and
scenario. Start with the [five-agent results and examples](docs/FIVE_AGENT_RESULTS.md).
The original 30-conversation two-buyer study remains preserved separately.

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

## Repository contents and local files

Commit the source, configurations, tests, README, and reports under `docs/`.
Keep credentials, `.env` files, `.venv/`, caches, and generated `runs/` out of Git;
the existing `.gitignore` excludes these paths. Share the completed report with
mentors alongside the repository link. No Python package release is required
to review this pilot.

Historical results were preserved during repository cleanup. Local VS Code
settings hide generated files to reduce explorer clutter; they do not delete
those files.
