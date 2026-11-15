# Archived working summary

These notes are preserved for history. Start with the [main README](../../README.md).

# Start here

For an explanation of the roles, code, and each game's decisions, read
[MEETING_REPORT.md](../MEETING_REPORT.md).

**The nine-game real-model study is now complete: 9 completed, 0 failed.**

Read [NINE_GAME_RESULTS.md](../NINE_GAME_RESULTS.md). It contains the full nine-game table, explains price versus profit, and gives three observations plus questions for the mentor meeting.

The main observations are:
- We observed bids changing across several negotiation rounds.
- One seller sold below its own reservation value, losing 20 credits despite 100% allocation efficiency.
- One tied-bid decision awarded the item to the lower-value buyer, giving 66.7% efficiency.

These are exploratory examples, not a reliable model ranking. Each configuration ran once.

## Which folders matter

| Location | What it is |
| --- | --- |
| `experiments/nine_games.json` | The configuration we actually ran for this study |
| `runs/experiments/nine-games-live/` | The nine real games, their logs, and the detailed report |
| `NINE_GAME_RESULTS.md` | The short meeting summary to read first |
| `runs/experiments/full-scripted/` | Earlier software rehearsal with fake players; not LLM results |
| `runs/experiments/pilot-live/` | Earlier interrupted 18-game plan; not this completed study |
| `runs/<timestamp-id>/` | Earlier individual demonstrations and setup failures |
| `tests/` | Automated software checks, not research experiments |
| `.venv/` and `__pycache__/` | Python dependencies and generated cache |

`report.html` is a formatted webpage for one batch. `events.jsonl` records decisions, `summary.json` records one outcome, and `console.txt` is a readable transcript. CSV files are supporting tables. None of these saved folders are agents left running.

Before this nine-game study there were two completed Luna-only demonstrations, three aborted live starts/episodes, and 75 scripted checks. They remain as historical records. They are not included in the nine-game results.

No historical files were deleted or moved. The next step is to read the short results summary and discuss the next research question with Oscar and Robin.
