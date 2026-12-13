# Storage: the learning log

All learner data lives in a **private git repo** (the "learning log"), never in the plugin repo. The scheduler (`scheduler/schedule.py`) owns the `*.json` files; skills edit only the Markdown files and `sessions/`.

## Finding the log
Look for the log in this order:
1. The `$LEARNING_LOG` env var.
2. A checkout named `learning-log` in the working directory, its parent, or `~`.
3. A repo attached to the session whose name contains `learning-log`.
4. **Self-attach.** Do this when steps 1–3 found nothing and something actually needs the log (a save, a review, `topics`, resuming a project). The repo is `$LEARNING_LOG_REPO` (`owner/name`) or, if that is unset, a learning-log repo named in the prompt or in a scheduled task's instructions (e.g. "repo <your username>/learning-log"). Do it at most once per session, without asking the user first:
   1. Try `git clone https://github.com/<repo> ~/learning-log`.
   2. If that's refused (or `gh api` answers "GitHub access to this repository is not enabled for this session"), **request access automatically**: load the tool with ToolSearch `select:mcp__claude-code-remote__add_repo` (if that misses, ToolSearch `add_repo`), call it with the owner, the repo and `access: "push"`, then clone exactly as its result instructs and use that checkout. Don't ask the user before calling it: the access prompt it raises is the confirmation.
   3. If there is **no `add_repo` tool** in the session, the session cannot grant itself access. Say so in one line and give the fix, then go on without the log: "I can't reach `<repo>` from this session. Add it as a repository to this environment / scheduled task (claude.ai/code → the task's settings → repositories), or set `LEARNING_LOG_REPO=<repo>` on an environment that has it attached." In a scheduled run, put this line in the notification too, so the user can fix it before the next run.

   For a hidden save, do this in the background subagent (or at the end of the reply), never in the middle of the user's work.

If there's still no log:
- **An approved save:** don't lose it. Print it as `⚠️ Not saved (no log access): "<idea>"`, with a one-line reason, so the user can save it later from a session that has the log.
- **Otherwise:** offer the guided setup once: "The review features need a learning log (a private GitHub repo). I can set it up for you in ~3 minutes. Set it up now? (y/n)". On yes, follow `instructions/setup.md` in the plugin (`../instructions/setup.md` from this file). The user can also start it any time with "set up learning companion".

Until then, work mode and study mode run without capture.

**First-time setup** in an empty log: create the layout below, run `schedule.py --log <log> plan`, commit "Initialise learning log", then push.

## Layout
```
items/<topic>/<id>.md        one idea per file (human-readable)
keys/<date>/<id>.md          answer keys, committed BEFORE the question is shown
sessions/<date>.json         graded results → `schedule.py ingest`
sessions/<date>.md           readable transcript: questions, answers, deep-dive notes
projects/<slug>.md           learning projects (learning-study)
questions.md                 questions notebook
state.json  topics.json  queue.json  costs.json  config.json  schedule.json   (scheduler-owned)
```

**Naming.** `topic` is a short kebab-case slug for a durable subject: `ode-integrators`, `monte-carlo`, `git-history`, `cpp-memory`, `quantum-spin`. Reuse an existing topic if possible (`schedule.py topics` lists them). An `id` is `<topic>-<short-slug>`, e.g. `ode-integrators-verlet-symplectic`.

## Project file `projects/<slug>.md` (learning-study)
At most 3 projects can have `status: open` at once.
```markdown
---
slug: monte-carlo-integration
status: open            # open | paused | done
driving_question: "How do I estimate high-dimensional integrals, and how wrong can the estimate be?"
created: 2026-12-08
source: "Claude teaches"          # or "Book X ch. 3", "lecture notes week 5"
next_date: 2026-12-09
next_cue: "on the train"
---
## Map
| # | Sub-question | Hooks onto | Status |
|---|---|---|---|
| 1 | Why does averaging random samples estimate an integral? | mean of a random variable | done |
| 2 | How does the error shrink with N, and why 1/√N? | variance, CLT | in progress |

## Sessions
| Date | Min | Sub-q | Rebuild gaps | Quiz predicted/actual |
|---|---|---|---|---|
| 2026-12-08 | 20 | 1 | forgot the (b−a) factor | 3/3 → 2/3 |

## Teach-back notes
- 2026-12-08: couldn't say why samples must be independent → start of next session.

## What I now know
(written by the learner at the end)
```

## Questions notebook `questions.md`
```markdown
# Things I don't know about
- [ ] Why does the CLT need finite variance? (2026-12-08, from project monte-carlo-integration)
- [x] How does git rebase rewrite history? (2026-12-01, added by me) → project git-internals
```
Add a question only with the user's yes, or when the user writes "add question: …".

## Item file `items/<topic>/<id>.md`
```markdown
---
id: ode-integrators-verlet-symplectic
topic: ode-integrators
created: 2026-12-08
source: "work: pendulum simulation energy drift"   # or "study: ..." 
---
**Idea:** Velocity Verlet is symplectic, so energy error stays bounded instead of drifting.
**Why it matters:** long simulations of conservative systems (pendulums, orbits).
**Example:** the double-pendulum energy plot drifted with RK4 over 1e5 steps but stayed bounded with Verlet.
**Variants to ask:** compare with RK4; what-breaks-if dt grows; transfer to molecular dynamics.
```
An item is ONE transferable idea, written so a question can be built from it months later without the original conversation.

To add one:
1. Write the file.
2. Run `schedule.py --log <log> add <id> --topic <topic>` (this queues it and replans).
3. Commit "Add item <id>".

## Answer key `keys/<date>/<id>.md`, written and committed BEFORE asking
```markdown
---
item: <id>
band: 1
block: what-breaks-if
order: 2                 # position in today's mixed sequence
# background: true       # only for a background question (then also topic: <topic>)
---
**Question:** <exact text shown to the learner>
**Key:** <the required ideas, plus foreseeable alternative correct answers>
**Rubric:** perfect: … / correct: … / imprecise: … / partial: … / wrong: …
```
Commit all of today's keys in ONE commit ("Keys for <date>") before showing the first question. Push it if a remote exists. Grade only against the committed key. If the key turns out to be wrong, say so, keep the commit, and add a correction note in the session file. Never silently re-grade.

## Session results `sessions/<date>.json`
```json
{"date": "2026-12-08", "results": [
  {"item": "<id>", "band": 1, "qtype": "what-breaks-if", "grade": "correct", "minutes": 1.5},
  {"background": true, "topic": "cpp", "item": "cpp-raii", "band": 1, "qtype": "explain-why", "grade": "partial", "minutes": 2}
]}
```
Grades are `perfect | correct | imprecise | partial | wrong` (see `question-types.md`); the scheduler maps them to `easy | good | hard | hard | miss`. A background result answered imprecise, partial or wrong becomes an item (write its `items/<topic>/<id>.md`); a perfect or correct one is only recorded in `config.json` → `background_asked`, so it isn't asked again.
Then:
1. Run `schedule.py --log <log> ingest sessions/<date>.json`. This updates items, topics and costs, and rebuilds the schedule.
2. Run `bonus accept|decline` if a bonus was offered.
3. Commit "Review <date>" and push.

## Scheduler rules (for reference; the code is authoritative)
- **Windows after success, by step:** 1, 2–4, 5–9, 15–27, 40–70, 90–150 days. Any day inside a window is fine.
- **Grades** (perfect = easy, correct = good, imprecise/partial = hard, wrong = miss):
  - good → next step;
  - easy → next step, later dates preferred;
  - hard → same step, earlier dates preferred;
  - miss → a 3–10 day window, one step down the ladder, and the question band steps down one level.
- **Bands:** two successes (easy counts double) raise the item's band, capped at 2. Expert topics never get band 0.
- **Topic score 0–100 = what you know, not how the last quizzes went:** 100 × Σ mastery of the topic's ideas ÷ the topic's `size` (estimated key ideas in the whole subject, default 40; set it with `schedule.py size <topic> N` when a topic or project starts: ~6–10 ideas per sub-question of the map or chapter of the course). An idea's mastery comes from the retention it has *proven*, its ladder step: 0.15 (remembered after a day), 0.3, 0.45, 0.65, 0.85, 1.0 (after 3–5 months). A background question answered well counts 0.3. So a good session moves the score a little, and only time plus correct recalls move it a lot.
- **Stage** (novice <25, developing <50, proficient <75, expert ≥75) uses the higher of the score and `work_level`. Work-time evidence (`schedule.py observe <topic> <grade>`) moves only `work_level`, so a topic you use well at work gets deeper explanations without inflating what you "know".
- **Budget:**
  - The **core** always fits `base_budget` (5 min) and holds the most urgent reviews.
  - When the queue holds ≥ `bonus_queue_threshold` items, an optional **bonus** (`bonus_budget`, 5 min) is offered.
  - Reviews are planned against the base budget. New-item intake is planned against base + learned acceptance rate × bonus.
  - At most `new_cap` (2) new items a day (4 on a bonus day).
- **Mixing:** each day's questions are ordered one at a time so that two questions on the same topic don't follow each other when avoidable. Items of one topic are also spread over the days inside their windows.
- **Background:** with `background_topics` set in `config.json`, every `background_every` days (default 2) one fresh question on the least recently asked of those topics is placed in the middle of the session, where it best breaks up a run of one topic.
- **Missed days:** overdue items go first, ranked by how overdue they are relative to their interval, onto the first day with room. Nothing piles up.
- **Capacity reality** (simulated): 5 min/day absorbs ~1 new item every 3 days, ~10 min ~1 every 1.5 days, ~15 min ~1 a day. Capture selectively. The queue is the buffer.
