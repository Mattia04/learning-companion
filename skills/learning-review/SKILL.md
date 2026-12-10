---
name: learning-review
description: >
  Daily spaced-repetition review of what the user captured while working and studying.
  Use for "quiz me", "review", "daily review", "today's questions", "what did I learn",
  "study session", "what's coming up", "how am I doing on <topic>", when a scheduled daily
  review fires, or to set up the daily reminder. Order and timing come from the plugin's
  scheduler; answer keys are committed before questions are shown; misses get a short tutoring
  exchange. Not for learning a new topic (learning-study) or doing a task (learning-work).
---

# Daily review

About 5 minutes of typed answers. The **scheduler decides what and in what order**; never pick items yourself. Read `shared/pedagogy.md`, `shared/question-types.md` and `shared/storage.md`, found in this skill's folder or in `../../shared/` in the plugin. Run the scheduler `SCHED` from `scheduler/schedule.py` in the same two places.

## 0. Setup checks
- **Find the learning log** (`storage.md` → "Finding the log", including step 4, self-attach). If there's still none, offer the guided setup (`instructions/setup.md` in the plugin, `../../instructions/setup.md` from here) and stop.
- **Pull** the log (`git pull`) so state from other sessions is current.

## 1. Build today's session (before the user sees anything)
If `keys/<today>/` already exists (for example, the morning task built it), reuse those keys: skip to section 2 and ask exactly those questions.

1. Run `SCHED --log <log> today` → `{core, bonus, bonus_offered, queue}`. If it returns `done_today: true`, say today's review is done, give the next review date from `forecast`, and stop (unless they ask for an extra study session → **learning-study**). Each row has: item, topic, band, stage, new, misses, file.
2. For each row in **core**, and in **bonus** when it's offered:
   - Read the item file.
   - Pick a block from `question-types.md` in that row's band. Avoid the block used last time (check the item's past keys in `keys/`). For an item with misses, prefer a *similar* variant over the identical question.
   - Write `keys/<today>/<id>.md` with the exact question, key and rubric.
3. **Commit all the keys in one commit** ("Keys for <date>"), and push. This step is mandatory: it is what stops the grading from bending toward the user's answers.

## 2. Ask
- Open with one line: `Today: N questions (~M min)`. If `bonus_offered`, add: `+ optional bonus: K more (~5 min) to work through your queue of Q new items. Want it at the end? (y/n)`
- Ask **one question at a time**, in the given order. The user **types** the answer. Don't hint before they answer.
- After each answer, grade it against the committed key only: `miss | hard | good | easy`, following the block's rubric. Then reply in two lines max:
  - **good/easy:** `✓ <grade>` plus one sentence that adds something the key has and the answer lacked (if anything).
  - **hard:** `~ hard` plus the missing piece.
  - **miss:** a **mini tutoring exchange**:
    1. Point out the specific error.
    2. Ask one guiding question, then let them try once more.
    3. Explain the mechanism, at most ~6 sentences, using a small example or sketch.
    4. Finish with a one-line takeaway.
    
    This may run past the 5 minutes; that's intended. The grade stays `miss`. The scheduler brings a similar question back in 3–10 days.
- If the key itself turns out to be wrong: say so, grade fairly against the corrected reasoning, and note the correction in the session file.

## 3. Close
1. Write `sessions/<date>.json` (results with band, qtype, grade, and roughly how many minutes each took) and `sessions/<date>.md` (questions, answers, grades, deep-dive notes).
2. Run `SCHED --log <log> ingest sessions/<date>.json`. If a bonus was offered, also run `SCHED --log <log> bonus accept` or `bonus decline`.
3. Commit "Review <date>" and push.
4. Finish with a 2–3 line summary:
   - what went well;
   - what's shaky, plus one suggestion (e.g. "deep mode on monte-carlo next time you touch it?");
   - the next review date and the queue size.

## Other requests
- **"What's coming up?"** → `SCHED --log <log> forecast`. Summarise the load and next date per topic. Also list the open projects in `projects/*.md` with their `next_date` and `next_cue`.
- **Due project sessions.** At the end of a review (section 3), if any open project has `next_date <= today`, add one line: `Project session due: <slug>, <next_cue>` (a session itself runs in **learning-study**).
- **"How am I doing on X?"** → `SCHED topics` plus that topic's recent session results.
- **Promote** an item → `SCHED promote <id>`.
- **Prune** the queue: `SCHED queue` lists waiting days. Offer to drop items that have waited for more than 60 days, as one line listing them. Only on the user's yes: run `SCHED drop <id>`, delete `items/<topic>/<id>.md`, then commit.

## Daily reminder (offer once, when the user first does a review)
Spaced review only works if it happens. Offer: "Want a daily reminder? Each morning, your questions get prepared and you get a notification." If they agree and scheduled tasks are available:
1. **Create one dedicated session** ("Daily learning review") with the learning-log repo attached. Tested: a task that starts a *fresh* session each day gets no repositories and can't reach a private log.
2. **Create a daily scheduled task** that wakes that session (persistent session, not a new session per run) at the user's chosen time. Its prompt: run sections 0–1 (pull, `today`, write and commit the keys, push), then check `projects/*.md` for open projects with `next_date <= today`, and send a push notification "📚 Today's review is ready: N questions (~M min)", adding " · project session: <slug> (<next_cue>)" for each due project. If only a project session is due, send "📚 Project session today: <slug> (<next_cue>)". Send nothing when nothing is due, and "⚠️ Review prep failed: <reason>" on failure.
3. **Answering:** the user opens that session whenever suits them and says "quiz me". The committed keys are reused.

The plugin must load in that session. In cloud environments, install it with a setup script (`claude plugin marketplace add <owner>/learning-companion` and `claude plugin install learning-companion@learning-companion`). If scheduled tasks aren't available, suggest a calendar reminder instead.
