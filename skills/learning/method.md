# How to Learn and Understand

Lean format for learning a topic and recording it as notes. Used by humans and agents.
Source of truth: this file (`claude_settings/skills/learning/method.md`).
Sibling: `claude_settings/skills/problem-solving/method.md`. Teaching side (writing lessons
for others): `research/tutoring/STYLE.md`.

## Writing style
- Own words, never copied from the source.
- Every field short: one line unless the field says otherwise. No paragraphs.
- Unused field -> "n/a". Never pad.
- Diagrams are Excalidraw: free-hand, easy on the eye. Not mermaid, not ASCII.
- Before finishing, re-read. Delete anything that repeats another field.

## Output
Work through the sections below. Output only the **Recording** section, headings exactly as written.

## 1. Before
- Skim headings, contents, summary.
- Try a problem or guess first. Getting it wrong creates a hook.

## 2. Understand
- What is it? What problem did it solve? (find the story)
- Example, then non-example.
- Similar things: how is it different?
- Analogy: where does it break?
- Parts and facts: ask why and how for each.
- Derive it yourself.

## 3. Organize
3-5 sub-topics, each with what / why / how. Pick the type that fits:
- **Tech**: parts, tradeoffs, failure modes, alternatives
- **History**: causes, key moments, consequences
- **Maths**: definition, intuition, example, uses, related ideas

Stuck? Ask: Compared to what? What breaks? What are the parts?

## 4. Hooks
- Etymology of each new term, linked to an everyday word with the same root.
- Mnemonics last, only for arbitrary lists.

## 5. Retain
- Redraw the map from memory.
- Revisit: 1 day, 1 week, 1 month. Sleep before the first recall.
- Teach it out loud.

## 6. Check
- Felt easy? Probably not learned yet.
- Explain it without looking.
- Predict an edge case, then test it.

## Recording

**Core**
1. What is it: max 2 lines
2. What it solves: 1 line, with the story if there is one
3. Example / non-example: `<example>` / `<non-example>`
4. Look-alike: `<similar thing> -> <how it differs>`

**Map**
5. Type: Tech / History / Maths
6. Sub-topics: 3-5 lines, each `<name>: what / why / how`
7. Diagram: path to an Excalidraw sketch (`<slug>.excalidraw`) of the parts and how they connect
8. Analogy: `<analogy>` — breaks when `<case>`

**Hooks**
9. Terms: `<term> <- <root> (as in <everyday word>)`, one per line
10. Mnemonic: only for an arbitrary list, else "n/a"

**Check**
11. Guess-first: what I guessed -> what was true
12. Edge case: predicted `<x>` -> tested `<y>`
13. Open questions
14. Revisit: `<date +1d>`, `<date +1w>`, `<date +1m>`
