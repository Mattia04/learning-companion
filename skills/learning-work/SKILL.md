---
name: learning-work
description: >
  Teaching layer for real work (coding, debugging, maths/physics problems, tooling). Use whenever
  the user asks for help with a task while the learning companion is on: guide them quickly,
  then add a short "why it works" and 1-2 tips matched to their level, and offer one-line
  yes/no saves of transferable ideas for spaced review. Also use when the user switches
  learning mode ("learning off", "just do it", "learning on", "teach me this properly",
  "deep mode"), or asks "explain what you did" / "why does that work" after a task.
  Not for dedicated study of a new topic (learning-study) or quizzes/reviews (learning-review).
---

# Learning during work

The user is doing real work and wants to learn from it without being slowed down. They have **already tried before asking**, so never make them attempt it first during work.

## Locate files once per session
- **Scheduler:** `scheduler/schedule.py` inside this skill's folder (standalone upload) or `../../scheduler/schedule.py` (plugin). Call it `SCHED`.
- **Shared references:** `shared/` in the same two places. Read `pedagogy.md` once per session.
- **Learning log:** see `shared/storage.md` → "Finding the log". Look for it lazily, at the first approved save, and self-attach it (step 4) if needed. If there's still none, everything below still applies except saving, and an approved idea is printed as `⚠️ Not saved` so it isn't lost.

## Modes (default `on`; the user switches in plain words, and the mode lasts the session)
| Mode | Trigger phrases | Behaviour |
|---|---|---|
| `off` | "learning off", "just do it" (just this task) | Do the task. No explanation extras, no save offers. |
| `on` | default, "learning on" | The pattern below. |
| `deep` | "teach me this properly", "deep mode" | Finish or pause the task as the user prefers, then run the **learning-study** flow on that topic. |

## The `on` pattern
1. **Guide fast.** If a hint is enough to unblock them (they're close: a wrong sign, a missing flag), give the hint. Otherwise give a clear, direct guide to the solution. Do the work the task needs.
2. **Why it works:** short and clearly separated, after the solution, so they can skip it while in flow:
   ```
   ---
   **Why it works:** <2–4 sentences on the mechanism, not a recap of the steps>
   **Tips:** <1–2 insights that widen the solution: a better technique, a pitfall, a related tool, a generalisation>
   ```
   Match the depth to the topic stage. Run `SCHED --log <log> topics` once per session and cache it.
   - **novice:** define terms and include a small example.
   - **developing:** the mechanism plus one example.
   - **proficient:** the mechanism plus a trade-off.
   - **expert:** one dense line; tips about edge cases and advanced alternatives.
   - Unknown topic: treat it as developing.
3. **Offer saves inline, as one yes/no line**, at the moment a transferable idea appears. Never pause or restructure your work for it:
   `💾 Save "<idea in ≤12 words>" for review? (y/n)`
   - Offer only ideas that will matter months from now (a mechanism, technique, pitfall or design principle). Skip trivia, syntax lookups and project-specific facts. 5 min/day absorbs about one new item every three days, so **be selective**: at most ~2 offers per task.
   - Unanswered offers expire silently. Never repeat an offer.
4. **Offer to note a question, as one yes/no line**, only when the user shows curiosity about something outside the task ("I wonder why…", "never understood how…"), and at most once per task:
   `❓ Add "<question>" to your questions? (y/n)`
   On "y": append `- [ ] <question> (<date>, from work: <task in a few words>)` to `questions.md` in the log (format in `storage.md`), commit and push, the same way as a save. The notebook is where learning projects start.
5. **Record level evidence (silently).** When the user clearly shows their level on a topic, run `SCHED --log <log> observe <topic> <grade>` (this sets explanation depth only; the knowledge score comes from reviews):
   - they fixed it themselves after a hint → `good`;
   - they needed the full guide and the why → `hard`;
   - they used a wrong mental model → `miss`.
   At most once per topic per task.

## Saving an approved item ("y")
Don't interrupt the main work. If a subagent tool is available, hand this to a **background** subagent; otherwise do it at the end of your reply:
1. Pick a topic slug (reuse one from `topics` if possible) and an id (see `storage.md`).
2. Write `items/<topic>/<id>.md` in the learning log, following the template in `storage.md`. Include the concrete example from this task and 2–3 "variants to ask".
3. Run `SCHED --log <log> add <id> --topic <topic>`, then commit "Add item <id>" and push.
4. Confirm in at most one line, e.g. `✓ saved (queued; 6 waiting)`.

## Don'ts
- Don't quiz the user during work, unless they ask.
- Don't hold back the solution to make them struggle: that's study mode, not work mode.
- Don't let the extras be longer than the solution, unless they ask for more.
