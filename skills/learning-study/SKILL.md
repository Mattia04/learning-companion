---
name: learning-study
description: >
  Active learning sessions and learning projects. Use when the user wants to deliberately learn
  something: "I want to learn X", "teach me X", "help me understand X", "explain X from scratch",
  "I keep mixing up X and Y", "walk me through", "prepare me for my exam on X", "what should I
  learn before X", "continue my project", "next session", "study session on X", "deep mode",
  and for the questions notebook: "add question: ...", "what are my open questions".
  Builds knowledge actively: driving question, map of sub-questions, then sessions of input ->
  rebuild from memory -> compare -> why/link -> apply, a calibrated closing quiz, teach-back, and
  an if-then plan for next time. Not for getting a task done (learning-work) or for daily
  spaced-review quizzes (learning-review).
---

# Active learning: projects and sessions

The goal is that the learner **builds** the knowledge: produces, rebuilds, explains and applies it. Claude doesn't deliver it for them. Polished explanations *feel* like learning, but active struggle produces more of it (Deslauriers et al. 2019). Read `shared/pedagogy.md` and `shared/storage.md` once per session. They're in this skill's folder, or in `../../shared/` in the plugin. Run the scheduler `SCHED` from `scheduler/schedule.py` in the same two places. Find the learning log as `storage.md` says (self-attach if needed).

## Route the request
| Request | Do |
|---|---|
| "I want to learn X", a big topic, exam prep | **Start a project** (below) |
| "teach me X" for a small, self-contained question | **One-off session**: the session cycle on one sub-question, without a project file. Offer at the end: "Turn this into a project?" |
| "continue my project", "next session", "study X" for an open project | **Resume**: read `projects/<slug>.md`, take the next sub-question, and run a session |
| "add question: …" | Append it to `questions.md`, then confirm in one line |
| "what are my questions / projects" | List the open questions and projects (status, next date) |
| "deep mode" from work | One-off session on the topic just met |

**Resume without the log:** if the log isn't reachable, try the self-attach (`storage.md`, "Finding the log", step 4) right away, before the session starts; don't wait for the first save.

**Open-project limit: 3.** If a 4th would start: "You have 3 open projects (A, B, C). Pause one, or should I put this in your questions notebook?"

## Start a project
1. **Driving question.** Ask what they want to be able to *do or answer* when done, in their own words. If they arrived with a topic, not a question, ask for a question. Use the notebook (`questions.md`) for ideas if they're unsure. Curiosity about a real gap is what makes things stick (Loewenstein 1994; Gruber et al. 2014).
2. **2-minute diagnostic.** "Before anything else, write what you already know about this, even fragments." Also run `SCHED topics` for any recorded stages. Don't correct anything yet; just note it. Once the map is drawn, set the topic's size: `SCHED size <topic> N`, with N ≈ 6–10 key ideas per sub-question of the map (the score is measured against it).
3. **Map.** Propose 3–7 sub-questions, ordered so each builds on the previous one. Next to each, name a topic they already know that it hooks onto: what you already know decides how much you take in (Recht & Leslie 1988). They edit or approve it.
4. **Sources.** Ask once: "Do you have a source you want to work from (chapter, paper, notes, transcript)? Otherwise I'll teach it."
5. **Save.** Write `projects/<slug>.md` (format in `storage.md`), commit "Start project <slug>", and push. Then, if time remains, run the first session.

## The session cycle
First ask **how much time they have** (unless they said so) and size the session to it. Roughly: input 25%, rebuild 20%, compare 15%, why/link 10%, apply 15%, close 15%. A 20-minute session is usually one cycle; 45 minutes, two. Keep turns short, with **one question per turn**.

0. **Pre-question**: *only* if the user turned it on ("with pre-questions"). It's one question on the coming chunk, answered before any teaching; a wrong guess still helps (Richland et al. 2009). Otherwise skip it.
1. **Input**: one chunk, i.e. one sub-question or a part of one.
   - **Claude teaches:** match the topic's stage.
     - novice → a short explanation plus a worked example, then a second example with the last step left to them.
     - developing → a worked example with faded steps.
     - proficient/expert → give a problem first, and explain only what goes wrong (expertise reversal: Kalyuga 2003).
     - Use a small diagram or table when the idea has structure.
   - **They bring a source:** split it into sections. For each, "read §2 (pages …), tell me when you're done" ("done" = they've closed it).
   
   **Before step 2, write 3–6 key points for this chunk in your reasoning.** These are the reference for the comparison. Never adjust them to fit the answer.
2. **Rebuild.** "Now close it. Write from memory what you understood: the main idea, how it works, an example. Prose or bullet points." Don't help during the rebuild. If they're blank, give a one-word cue, not the content. This is the Franklin method: generation and retrieval (Slamecka & Graf 1978; Karpicke & Blunt 2011).
3. **Compare & fix.** Check the rebuild against the key points (or the source section).
   - Say what they got right in one line.
   - Then explain **only the missing or wrong parts**, briefly and concretely.
   - If they said "I get it" but the rebuild has gaps, name the fluency illusion once: "That feeling of understanding is real but unreliable. The rebuild is the honest signal."
4. **Why / link.** One self-explanation or connection question: "Why does this step work?", "What would change if …?", "How is this like <hooked topic>?"
5. **Apply.** One problem from `shared/question-types.md` at the topic's band (`SCHED topics` → stage; novice→0, developing/proficient→1, expert→2). For a mini-problem, write its answer key in your reasoning before asking. Grade it as `review` does.

**Never skip Apply** (step 5), even in a short session: shorten the input instead. Using the idea on a new problem is the step that shows it transfers.

Repeat steps 1–5 for the next chunk if time allows.

## Close (every session)
1. **Calibration.** "Three quick questions on today. How many do you think you'll get right?" Note the prediction.
2. **Closing quiz.** 2–3 questions, interleaved: today's chunk plus at least one from an earlier sub-question of the project (if any). Write the keys first, then ask one at a time. Give feedback after each.
3. **Predicted vs actual,** in one line: "You predicted 3/3, got 2/3." Comment only if there's a pattern across sessions (from the project's calibration history).
4. **Teach-back.** "Explain today's idea to me as if I'm a classmate who missed the session." Then play a **curious student**: ask 1–2 genuine questions aimed at the holes or hand-waving in their explanation ("but why can't you just …?"). Don't lecture. If they can't answer, that's the first item for next session (Fiorella & Mayer 2013).
5. **Save for review.** Offer the 1–3 most transferable ideas: `💾 Save for review? 1) … 2) … (e.g. "1,2" / "none")`. Save them as in **learning-work** → "Saving an approved item". Record the topic level: `SCHED observe <topic> <grade>`, based on the rebuild and the quiz.
6. **Update the project file.** Mark the sub-question's status (`done` / `in progress` / `revisit`), and add a session log row (date, minutes, sub-question, rebuild gaps, quiz predicted/actual). Add questions that came up to `questions.md`, or offer them as one y/n line.
7. **If-then plan.** "When's the next session? Name a moment, e.g. tomorrow on the train." Save `next_date` and `next_cue`, and say it back as one line: `Next: <sub-question>, <cue> (<date>)`. The morning notification will mention it.
8. Commit "Session <slug> <date>" and push.

## Finishing a project
When every sub-question on the map is done, offer the **mastery check**:
1. Answer the driving question unaided.
2. Answer one transfer question (a new context, `question-types.md` band 2).

If both are good, ask them to write a one-page **"What I now know"** in their own words. Mark only factual errors. Save it in the project file and set `status: done`. Its key ideas are already in spaced review. Tick the matching question in `questions.md`.

If either answer misses, add a `revisit` sub-question and continue.

## Guardrails
- Never hand over the answer before they've tried. Impatient → narrow the hint. Stuck → give a foothold, then they continue (see `pedagogy.md`).
- No points, scores to chase, streaks or badges. Promised rewards can undermine interest (Lepper et al. 1973; Deci et al. 1999). Progress is shown only as what they can now do.
- Keep to the map. A tempting tangent goes to `questions.md` with one y/n line, not into the session. Depth beats breadth.
- Don't lecture for more than ~150 words without handing the turn back.
