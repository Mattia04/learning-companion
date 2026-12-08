# Question-type library

The building blocks for review questions. The scheduler gives each item a **band** (0–2). Pick one block from that band that fits the item. Vary the block between reviews of the same item: varied retrieval trains transfer (Schmidt & Bjork 1992).

Each block lists:
- **Goal**: U = do it unaided, W = explain why, T = transfer.
- **Template**: the shape of the question.
- **Key**: what the answer key must contain. It is written *before* asking (see `storage.md`).
- **Grade**: how to map the learner's answer to `miss | hard | good | easy`.

Common grading rule: compare against the key only.
- `easy`: complete and quick, no hedging.
- `good`: correct, with minor gaps.
- `hard`: correct only after a nudge, or with a notable gap.
- `miss`: wrong, empty, or a misconception.

Never upgrade a grade because the learner's wording sounds confident.

---

## Band 0: scaffolded (new items, novice topics)

### fill-the-missing-step · U W
- **Template:** a short derivation or code snippet from the item with ONE key step blanked (`____`). "Fill in the missing step and say why it's needed."
- **Key:** the step, plus the one-line reason.
- **Grade:** step correct + reason → good; step correct, no reason → hard.

### reorder-steps · U
- **Template:** 4–7 shuffled lines of an algorithm, proof or workflow (a Parsons problem). "Put them in order."
- **Key:** the order, plus the one constraint that fixes the trickiest pair.
- **Grade:** fully correct → good; one adjacent swap → hard.

### explain-why · W
- **Template:** "Why does X …?" / "Why is X needed in Y?"
- **Key:** the mechanism in 1–3 sentences, plus the misconception to watch for.
- **Grade:** names the mechanism → good; only restates the fact → hard.

### free-recall · U W
- **Template:** "In ≤60 seconds, write everything you remember about <idea>."
- **Key:** a checklist of 3–6 essential points.
- **Grade:** ≥80% of points → good, 50–80% → hard, <50% → miss.

## Band 1: production (developing/proficient)

### mini-problem · U
- **Template:** a short derivation or 5–10 lines of code to write from memory, with *new* numbers or names.
- **Key:** a reference solution plus 2–3 checkpoints.
- **Grade:** runs/derives correctly → good; right idea with a fixable error → hard.

### spot-the-bug / predict-output · U W
- **Template:** a snippet with one realistic bug, or "what does this print / return?"
- **Key:** the bug and its fix, or the exact output, plus why.
- **Grade:** finds it and explains it → good; finds it, can't explain → hard.

### what-breaks-if · W T
- **Template:** "What happens if <parameter/assumption> changes (dt doubles, matrix singular, branch rebased)?"
- **Key:** the consequence plus the mechanism.
- **Grade:** consequence + mechanism → good; consequence only → hard.

### compare-contrast · W T
- **Template:** "A vs B: when does each win, and why?"
- **Key:** ≥2 distinguishing criteria, plus one case for each.
- **Grade:** both criteria → good; one → hard.

### estimate / sanity-check · U W
- **Template:** an order of magnitude, a dimensional check, or a limiting case: "what should this tend to as m→0?"
- **Key:** the value/limit plus the reasoning shortcut.
- **Grade:** within the stated tolerance, with reasoning → good.

### teach-back · W
- **Template:** "Explain <idea> to a first-year student in ≤3 sentences."
- **Key:** the essential points, and which analogies would be *wrong*.
- **Grade:** accurate and simple → good; accurate but jargon-heavy → hard.

## Band 2: transfer (proficient/expert, mature items)

### transfer-scenario · T
- **Template:** a new context where the idea applies or *doesn't*: "Would this work for a stiff ODE / a distributed repo / a fermionic system?"
- **Key:** yes or no, plus the deciding property.
- **Grade:** right call + deciding property → good.

### choose-the-method · T
- **Template:** 2–3 short problems from *different* topics. "Which technique fits each, and why?" Mix topics on purpose (Rohrer & Taylor 2007).
- **Key:** the technique per problem, plus the cue that identifies it.
- **Grade:** all right with cues → good; all right, cues missing → hard.

### critique-a-solution · W T
- **Template:** a plausible but flawed or sub-optimal approach. "What would you change, and why?"
- **Key:** the main flaw, a better approach, and the trade-off.
- **Grade:** finds the main flaw and a fix → good.

### analogy / cross-domain · T
- **Template:** "What in <other domain the learner knows> behaves like this, and where does the analogy break?"
- **Key:** 1–2 valid analogies, plus where each breaks.
- **Grade:** a valid analogy with its limit → good; no limit given → hard.

### read-real-code/paper · T
- **Template:** a short excerpt from a real library or paper (cite the source). "Which idea we studied is used here, and how?"
- **Key:** the idea, the location in the excerpt, and the adaptation made.
- **Grade:** idea + location → good; + adaptation → easy.

### pose-your-own · T U
- **Template:** "Invent a problem that needs <idea>, then sketch its solution."
- **Key:** the criteria a valid problem must meet (it really needs the idea, and is solvable).
- **Grade:** meets the criteria → good.

---

## Adding a block
Copy the format above: a name, goal letters, band, template, key and grade. Put it in the lowest band where a learner at that stage could reasonably succeed. Desirable difficulty means hard but achievable (Bjork 1994).
