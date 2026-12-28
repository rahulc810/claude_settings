# Problem Solving and Documenting

Lean format for solving problems and recording them. Used by humans and agents.
Source of truth: this file (`claude_settings/skills/problem-solving/method.md`). The wiki
copy at `knowledge/problem-solving.md` is a mirror. Sibling: `claude_settings/skills/learning/method.md`.

## Writing style
- Every field is one line, max ~20 words. No paragraphs.
- Unused field -> "n/a". Never pad.
- Cut anything that doesn't help someone act or revisit.
- Before finishing, re-read. Delete any field over one line or repeating another.

## Output
Think using the sections below. Output only the **Recording** section, headings exactly as written.

## Why is it hard?
1. **Obstacle**: unexpected or never-seen-before fact
2. **Scale/Complexity**
3. **Unknowns**: missing information, fuzzy

## Tools
1. **Simplify**: remove the obstacle, add it back slowly. Solve the simpler version.
2. **Shrink scale**: grow it back progressively.
3. **Reframe**
   - Visual representation
   - Change point of view: restate from the user's, the data's, or the failing component's view
   - Zoom out: state the problem in 1 sentence
   - Find a closer or similar problem
4. **Decompose** into smaller parts
5. **Work backwards**
6. **Analogy**

## Steps
1. Understand the problem (use tools to understand)
2. Name the "hard" part
3. Pick a tool for the next part
4. If stuck -> change tool
5. Verify it answers the original problem. Stop when good enough.

## Recording

**Problem + Solution (one line each)**
1. Obstacle/Hard part: `<problem> -> <fix>`
2. Scale: `<problem> -> <fix>`
3. Unknowns: `<problem> -> <fix>` [resolved / assumed / open]

**Solution only**
4. Tools: tried, what worked, what didn't
5. Why it works + analogy
6. Limits and exceptions
7. Alternatives rejected, and why

**Operational**
8. Status: Done / Deferred / Dropped
9. Learning: one line, transferable to other problems
10. Revisit trigger
