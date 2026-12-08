# learning-companion

A Claude plugin that turns everyday work with Claude into lasting learning, built on what the learning-science research supports: retrieval practice, spacing, interleaving, generation (rebuilding from memory), self-explanation, teach-back, calibration, worked examples that fade, and level-matched explanations. See [`shared/pedagogy.md`](shared/pedagogy.md) for the evidence.

## What it does
| Mode | When | What happens |
|---|---|---|
| **Work** (`learning-work`) | any real task | Fast guidance (you already tried), then a short *why it works* + 1–2 tips matched to your level. Transferable ideas are offered as one line: `💾 Save "…" for review? (y/n)` |
| **Study** (`learning-study`) | "I want to learn X", "teach me X", "continue my project", exam prep | **Learning projects**: your driving question → a map of 3–7 sub-questions hooked onto what you know → sessions sized to your time: input → rebuild from memory → compare (only gaps explained) → why/link → apply → predicted-vs-actual quiz → teach-back to a curious student → if-then plan for next time. Max 3 open projects. A mastery check closes a project. |
| **Review** (`learning-review`) | "quiz me", daily | ~5 min of typed answers. Answer keys are committed *before* you answer. Misses get a short tutoring exchange and come back in 3–10 days |

**Questions notebook:** "add question: …" (or say yes to `❓ Add "…" to your questions? (y/n)` during work) keeps a list of things you want to understand. New projects start from it. Due project sessions show up in the morning notification.

Switch the work mode any time: "learning off" / "just do it", "learning on", "teach me this properly" (deep).

### The scheduler
`scheduler/schedule.py` (Python, standard library only) decides what is reviewed when:
- **Flexible windows after each success:** 1, 2–4, 5–9, 15–27, 40–70, 90–150 days. A miss gives a 3–10 day window and an easier question type.
- **Daily load:** it moves items within their windows to keep each day inside your budget, and mixes topics.
- **Gentle intake:** at most 2 new items a day.
- **Pauses:** after missed days, the overdue items are spread out over the following days.
- **Adaptive bonus:** a guaranteed 5-minute core, plus an optional 5-minute bonus when new items are queued. It learns how often you accept the bonus and plans with that.
- **Level tracking:** a level per topic (novice → developing → proficient → expert) from your answers. It sets the question difficulty and how deep explanations go.
- **Simulations:** `python3 scheduler/simulate.py` runs one. Tests: `python3 -m pytest scheduler`.

> Capacity reality: 5 min/day absorbs about one new idea every three days. The skills therefore offer saves selectively, and the queue absorbs the rest.

## Install
**Claude Code (plugin):**
```
/plugin marketplace add Mattia04/learning-companion
/plugin install learning-companion@learning-companion
```
The plugin's SessionStart hook loads the always-on rules into every session.

**claude.ai (all devices):**
1. Run `./scripts/build.sh`, then upload each zip from `dist/` under Settings → Capabilities → Skills.
2. Paste [`instructions/always-on.md`](instructions/always-on.md) into Settings → Profile → custom instructions.
3. Turn off the built-in "learn" skill so the two don't compete.

## Get the most out of it
1. **Create a private learning-log repo** (any name containing `learning-log`). All your items, answer keys and session results live there. In cloud environments, set the environment variable `LEARNING_LOG_REPO=owner/learning-log`. Any session then attaches the log by itself the first time it needs it, so you don't have to select it when you start a session. Locally, set `LEARNING_LOG=/path/to/checkout`. Claude sets up the layout the first time.
2. **Turn on the daily reminder.** After your first review, accept Claude's offer. Claude creates a dedicated "Daily learning review" session with your log attached, plus a morning task that prepares and commits that day's questions there and notifies you. Then, whenever it suits you, open that session and say "quiz me".
3. **Cloud sessions:** add the two `claude plugin` install commands above to your environment's setup script, so every session has the plugin.
4. **Answer by typing.** Grading against a pre-committed key only works if you commit to an answer.
5. **Say yes sparingly.** Save mechanisms, techniques and pitfalls; skip trivia.

Limitation: claude.ai chat can't reach a private git repo, so reviews and saving items need Claude Code. Explanations and study mode work everywhere.

## Extending
Add question types to [`shared/question-types.md`](shared/question-types.md) using the format there. Scheduler constants are at the top of `scheduler/schedule.py`; per-user settings go in the log's `config.json`.
