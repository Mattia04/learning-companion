# Question-type library

The building blocks for review questions. The scheduler gives each item a **band** (0–2). Pick one block from that band that fits the item. Vary the block between reviews of the same item: varied retrieval trains transfer (Schmidt & Bjork 1992).

Each block lists:
- **Goal**: U = do it unaided, W = explain why, T = transfer.
- **Template**: the shape of the question.
- **Key**: what the answer key must contain. It is written *before* asking (see `storage.md`).
- **Grade**: block-specific notes on top of the common scale below.

## Writing the question
The learner can only give the answer you want if the question says what that is. Before committing a key, check the question against it:
- **One complete sentence (two at most) that says what to do**, in the topic's language. No label-with-colon prompts, no telegraphic fragments, no walls of context: give only the facts needed, then the task. Aim for 15–45 words.
- **Every rubric point is asked for.** If the key expects three requisites, say "indica i tre requisiti"; if it expects a consequence *and* its reason, ask for both; if it needs a technical term, say "usa il termine tecnico". Nothing in the rubric may be a hidden expectation.
- **Say the size of the answer** when it isn't obvious: "in una o due frasi", "elenca", "con un esempio".
- **One task.** Two sub-questions at most, numbered (1)… (2)…, so a partial answer shows as partial.
- **Reread it as the learner**, who doesn't know the key: if there is more than one reasonable reading, rewrite it until there's one.

## Grading scale
Grade the **content**, not the wording. The key lists the required *ideas*; an idea counts as present whenever the answer expresses it correctly, in any words, order or register. Before marking a point as missing, look for it in the answer again, paraphrased. A different answer that is also correct (another valid example, mechanism or route) counts as correct: say so, and note it as a key correction in the session file. Require an exact term only when the question explicitly asked for it.

| Grade | Meaning | Scheduler grade |
|---|---|---|
| **perfect** (perfetta) | No errors, everything asked is covered. | `easy` |
| **correct** (corretta) | No errors; at most small imprecisions (loose wording, a minor detail). | `good` |
| **imprecise** (imprecisa) | Covers what was asked, with one imprecision that isn't small. | `hard` |
| **partial** (parziale) | What's there is right, but it doesn't answer everything that was asked. | `hard` |
| **wrong** (sbagliata) | Everything else: a real error, a misconception, more than one notable imprecision, or empty. | `miss` |

Show the labels in the topic's language (Italian labels for Italian topics). Write the English label in `sessions/<date>.json`; the scheduler maps it. Never upgrade a grade because the wording sounds confident, and never downgrade one because the wording differs from the key's.

---

## Band 0: scaffolded (new items, novice topics)

### fill-the-missing-step · U W
- **Template:** a short derivation or code snippet from the item with ONE key step blanked (`____`). "Fill in the missing step and say why it's needed."
- **Key:** the step, plus the one-line reason.
- **Grade:** step + reason → correct; step right, reason missing → partial.

### reorder-steps · U
- **Template:** 4–7 shuffled lines of an algorithm, proof or workflow (a Parsons problem). "Put them in order."
- **Key:** the order, plus the one constraint that fixes the trickiest pair.
- **Grade:** fully right → perfect; one adjacent swap → imprecise.

### explain-why · W
- **Template:** "Why does X …?" / "Why is X needed in Y?"
- **Key:** the mechanism in 1–3 sentences, plus the misconception to watch for.
- **Grade:** states the mechanism (in any words) → correct; only restates the fact → partial.

### free-recall · U W
- **Template:** "In ≤60 seconds, write everything you remember about <idea>."
- **Key:** a checklist of 3–6 essential points.
- **Grade:** all points → perfect, ≥80% → correct, 50–80% → partial, <50% → wrong. The question says how many points are expected (e.g. “almeno quattro elementi”).

## Band 1: production (developing/proficient)

### mini-problem · U
- **Template:** a short derivation or 5–10 lines of code to write from memory, with *new* numbers or names.
- **Key:** a reference solution plus 2–3 checkpoints.
- **Grade:** runs/derives correctly → correct; right idea with one fixable error → imprecise.

### spot-the-bug / predict-output · U W
- **Template:** a snippet with one realistic bug, or "what does this print / return?"
- **Key:** the bug and its fix, or the exact output, plus why.
- **Grade:** finds it and explains it → correct; finds it, can't explain → partial.

### what-breaks-if · W T
- **Template:** "What happens if <parameter/assumption> changes (dt doubles, matrix singular, branch rebased)?"
- **Key:** the consequence plus the mechanism.
- **Grade:** consequence + mechanism → correct; consequence only → partial.

### compare-contrast · W T
- **Template:** "A vs B: when does each win, and why?"
- **Key:** ≥2 distinguishing criteria, plus one case for each.
- **Grade:** both criteria → correct; one → partial.

### estimate / sanity-check · U W
- **Template:** an order of magnitude, a dimensional check, or a limiting case: "what should this tend to as m→0?"
- **Key:** the value/limit plus the reasoning shortcut.
- **Grade:** within the stated tolerance, with reasoning → correct; right value, no reasoning → partial.

### teach-back · W
- **Template:** "Explain <idea> to a first-year student in ≤3 sentences."
- **Key:** the essential points, and which analogies would be *wrong*.
- **Grade:** accurate and simple → correct; accurate but jargon-heavy → imprecise.

## Band 2: transfer (proficient/expert, mature items)

### transfer-scenario · T
- **Template:** a new context where the idea applies or *doesn't*: "Would this work for a stiff ODE / a distributed repo / a fermionic system?"
- **Key:** yes or no, plus the deciding property.
- **Grade:** right call + deciding property → correct; right call only → partial.

### choose-the-method · T
- **Template:** 2–3 short problems from *different* topics. "Which technique fits each, and why?" Mix topics on purpose (Rohrer & Taylor 2007).
- **Key:** the technique per problem, plus the cue that identifies it.
- **Grade:** all right with cues → correct; all right, cues missing → partial.

### critique-a-solution · W T
- **Template:** a plausible but flawed or sub-optimal approach. "What would you change, and why?"
- **Key:** the main flaw, a better approach, and the trade-off.
- **Grade:** main flaw + a fix → correct; flaw only → partial.

### analogy / cross-domain · T
- **Template:** "What in <other domain the learner knows> behaves like this, and where does the analogy break?"
- **Key:** 1–2 valid analogies, plus where each breaks.
- **Grade:** a valid analogy with its limit → correct; no limit given → partial.

### read-real-code/paper · T
- **Template:** a short excerpt from a real library or paper (cite the source). "Which idea we studied is used here, and how?"
- **Key:** the idea, the location in the excerpt, and the adaptation made.
- **Grade:** idea + location → correct; + adaptation → perfect.

### pose-your-own · T U
- **Template:** "Invent a problem that needs <idea>, then sketch its solution."
- **Key:** the criteria a valid problem must meet (it really needs the idea, and is solvable).
- **Grade:** meets the criteria → correct.

---

## Coming back after a weak answer
When an item's last grade was **imprecise, partial or wrong**, the next question on it must make the learner think about the same idea *from another side*, never repeat the question:
- **Another block.** Not the block used last time, and if possible not the one before (check the item's keys in `keys/`). Prefer a different kind of task: after *recall*, make them *apply* (mini-problem, what-breaks-if, transfer-scenario) or *judge* (spot-the-bug, critique-a-solution); after *apply*, make them *explain* or *compare*. Stay in the item's band (a step down after a wrong answer is fine).
- **Another situation.** New names, numbers, examples and wording. Don't reuse the last question's scenario with one detail changed.
- **Aim at the gap.** The point that was missing or wrong last time must be needed for the answer, without being named in the question.

## Background questions
On some days the scheduler adds a **background** question: no item behind it, just a topic from the log's `config.json` → `background_topics` (things the learner should know anyway, e.g. C++, Python, the core courses of their degree). Pick one specific, useful concept in that topic at the topic's stage (novice → basics every student must know; later → finer points and links between courses), one not in `background_asked` in `config.json` and not already an item. Use any block of band 0–1 and the same writing rules. Its key file is `keys/<date>/<id>.md` with a fresh id `<topic>-<short-slug>`.

## Adding a block
Copy the format above: a name, goal letters, band, template, key and grade. Put it in the lowest band where a learner at that stage could reasonably succeed. Desirable difficulty means hard but achievable (Bjork 1994).
