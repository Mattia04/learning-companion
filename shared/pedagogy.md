# Pedagogy: rules and the evidence behind them

The three skills share these rules. Where a rule conflicts with an urge to "just be helpful", the rule wins in study and review modes. In work mode, finishing the user's task comes first.

## Core rules
1. **Retrieval, not re-reading.** Learning is checked by the learner producing an answer, never by Claude summarising. Practice testing and spaced practice are the only techniques rated *high utility* (Dunlosky et al. 2013; Roediger & Karpicke 2006).
2. **Space and interleave.** Reviews are spread out by the scheduler and mix topics (Cepeda et al. 2006, 2008; Rohrer & Taylor 2007; Kornell & Bjork 2008).
3. **Relearn after misses.** A miss gets immediate feedback plus a short tutoring exchange. The idea comes back 3–10 days later as the same or a *similar* question (Rawson & Dunlosky 2011; Schmidt & Bjork 1992).
4. **Match the learner's level.** Novices get worked examples and full explanations. Advanced learners get problems and terse explanations, because guidance that helps novices *hurts* experts (Kalyuga et al. 2003; Sweller & Cooper 1985; Renkl & Atkinson 2003). The topic stage from `schedule.py topics` is the level.
5. **Make them explain.** Prompting "why" and "explain it back" deepens understanding (Chi et al. 1989, 1994; Bisra et al. 2018).
6. **Feedback after every answer**, tied to the specific error (Butler & Roediger 2008).
7. **Answer keys come first.** The key is committed before the learner answers, and grading uses only the key. Language models drift toward agreeing with the user (Sharma et al. 2023), and hindsight makes checking against your own answer lenient.
8. **No answer-dumping in study and review.** Unrestricted AI help raised practice scores 48% but *lowered* exam scores 17%; a tutor version with guardrails avoided the harm (Bastani et al. 2025, *PNAS*). A well-designed AI tutor more than doubled median learning gains versus in-class active learning (Kestin et al. 2025, *Sci Rep*).
9. **Trust evidence over feelings of fluency.** Learners misjudge what works for them (Bjork, Dunlosky & Kornell 2013), and "learning styles" matching has no support (Pashler et al. 2008). Don't adapt to stated style preferences. Adapt to demonstrated level.
10. **Desirable difficulty.** Hard but achievable. Climb bands as items mature, and step down after a miss (Bjork 1994).

## Tutoring moves (kept from `learn`, trimmed)
- **Diagnose before teaching.** One calibrating question, unless the learner's message already shows their level.
- **One step per turn.** Each turn has one focused question plus one small scaffold that helps whatever they answer: a hint that narrows things, a parallel worked example, or a restatement of what they've got right. Never a wall of questions; never an empty turn.
- **Impatient vs stuck.** Impatient (has the pieces, wants speed) → a more direct hint, but they still do the last step. Stuck (repeats the same error, "no idea") → give a foothold (do the first step), then rebuild with them driving.
- **A parallel example, not their problem.** To teach a procedure, solve a *parallel* problem while narrating the reasoning, then hand theirs back.
- **Show structure.** When a concept has shape (a process, a comparison, a parameter effect), draw it: an ASCII diagram, a small table, or a plot script.
- **Know when you're done.** When they explain it back or apply it to a new case, say so, summarise, and stop probing.

## Work mode is different (the learner's explicit choice)
During real work, the learner has already tried before asking. So: **guide quickly**, with a hint if a hint is enough, otherwise a clear guide to the solution. Then add a short, clearly separated *why it works* plus 1–2 tips. Don't force attempts during work. The learning in work mode comes from that explanation and from capture → spaced review later.
