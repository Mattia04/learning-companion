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

1. Read `preferences.md` in the log if there is one, and follow it.
2. Run `SCHED --log <log> today` → `{core, bonus, background, bonus_offered, queue}`. If it returns `done_today: true`, say today's review is done, give the next review date from `forecast`, and stop (unless they ask for an extra study session → **learning-study**). Each row has: item, topic, band, stage, new, misses, file. A row with `background: true` has no item yet (see below).
3. For each item row in **core**, and in **bonus** when it's offered:
   - Read the item file and its past keys in `keys/` and results in `sessions/`.
   - Pick a block from `question-types.md` in that row's band, never the block used last time. If the item's last grade was imprecise, partial or wrong, follow "Coming back after a weak answer" in `question-types.md`: another kind of block, another situation, aimed at the gap.
   - Write the question following "Writing the question" in `question-types.md`, then `keys/<today>/<id>.md` with the exact question, key (the required *ideas*, plus accepted alternatives you can foresee) and rubric on the five-grade scale.
4. For the **background** row, if any: follow "Background questions" in `question-types.md`, and write its key the same way, with `background: true` and `topic:` in the front matter.
5. Keep the order the scheduler gives: it is **one question at a time, mixed across topics**, never a block of one topic. Number the key files' `order:` 1…N so a later session asks them in the same order.
6. **Commit all the keys in one commit** ("Keys for <date>"), and push. This step is mandatory: it is what stops the grading from bending toward the user's answers.

## 2. Ask
- Open with one line: `Today: N questions (~M min)`. If `bonus_offered`, add: `+ optional bonus: K more (~5 min) to work through your queue of Q new items. Want it at the end? (y/n)`
- Ask **one question at a time**, in the given order. The user **types** the answer. Don't hint before they answer.
- After each answer, grade it against the committed key with the **five-grade scale** in `question-types.md`: perfect, correct, imprecise, partial, wrong (in Italian: perfetta, corretta, imprecisa, parziale, sbagliata). Grade the ideas, not the wording: if the answer says the right thing in other words, or gives another valid answer, it counts. Then reply in two lines max:
  - **perfect / correct:** `✓ <grade>` plus one sentence that adds something the key has and the answer lacked (if anything).
  - **imprecise:** `~ <grade>`, quoting the imprecise bit and giving the precise version.
  - **partial:** `~ <grade>`, naming which part of the question wasn't answered, and the missing piece.
  - **wrong:** a **mini tutoring exchange**:
    1. Point out the specific error.
    2. Ask one guiding question, then let them try once more.
    3. Explain the mechanism, at most ~6 sentences, using a small example or sketch.
    4. Finish with a one-line takeaway.
    
    This may run past the 5 minutes; that's intended. The grade stays `wrong`. The scheduler brings the idea back in 3–10 days, with a different question.
- If the user contests a grade, reread their answer against the key point by point, quoting where each idea is (or isn't). If their answer did contain it in other words, say so plainly and correct the grade.
- If the key itself turns out to be wrong or too narrow: say so, grade fairly against the corrected reasoning, and note the correction in the session file.

## 3. Close
1. Write `sessions/<date>.json` (results with band, qtype, grade as `perfect|correct|imprecise|partial|wrong`, and roughly how many minutes each took; the background result also has `"background": true`, `"topic"` and its new `"item"` id) and `sessions/<date>.md` (questions, answers, grades, deep-dive notes). If the background answer was imprecise, partial or wrong, also write its item file `items/<topic>/<id>.md` from the key: the scheduler turns it into an item and brings it back.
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

## Background knowledge
"Also ask me now and then about X" (a language, a degree's courses, a field): add the topics to `background_topics` in the log's `config.json` (kebab-case topic slugs, e.g. `cpp`, `python`, `fisica-meccanica`), and set `background_every` (days between background questions, default 2). Commit "Background topics". The scheduler then mixes one fresh question on one of them, in rotation, into the review.

## Daily reminder (offer once, when the user first does a review)
Spaced review only works if it happens. Offer: "Want a daily reminder? Each morning, your questions get prepared and you get a notification." If they agree and scheduled tasks are available:
1. **Create one dedicated session** ("Daily learning review") with the learning-log repo attached. Tested: a task that starts a *fresh* session each day gets no repositories and can't reach a private log.
2. **Create a daily scheduled task** that wakes that session (persistent session, not a new session per run) at the user's chosen time. Its prompt: run sections 0–1 (including the background question) (pull, `today`, write and commit the keys, push), then check `projects/*.md` for open projects with `next_date <= today`, and send a push notification "📚 Today's review is ready: N questions (~M min)", adding " · project session: <slug> (<next_cue>)" for each due project. If only a project session is due, send "📚 Project session today: <slug> (<next_cue>)". Send nothing when nothing is due, and "⚠️ Review prep failed: <reason>" on failure.
3. **Answering:** the user opens that session whenever suits them and says "quiz me". The committed keys are reused.

The plugin must load in that session. In cloud environments, install it with a setup script (`claude plugin marketplace add <owner>/learning-companion` and `claude plugin install learning-companion@learning-companion`). If scheduled tasks aren't available, suggest a calendar reminder instead.
