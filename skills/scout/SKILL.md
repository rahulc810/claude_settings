---
name: scout
description: Before deciding, find what already exists outside this repo — libraries, other implementations, docs, community reports — and return a compared candidate set with an adopt / borrow / reject-with-reason verdict. Trigger on:- scout, prior art, how do others do this, is there a library for this, has this been solved, what's the standard approach.
argument-hint: "the question, in one sentence"
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, WebFetch, WebSearch
---

# Scout

The default failure is designing from your own head. This goes out first, looks at what
other people built, and comes back with a verdict — including "nothing fits, here's why".

## When to use this

- A live question whose answer probably exists somewhere: a library, a pattern, a
  standard, someone's reported setup.
- Before `/designit`, so its Considered Approaches start from real candidates.
- Skip when the answer is one fact (just look it up), or when the point is understanding
  how something works (`/learning`). To settle between candidates by running them, take
  the shortlist to `/prototype`.

## Procedure

1. **State the question** in one sentence, and the decision it blocks. If it won't fit in
   one sentence, narrow it before searching.
2. **Read our own earlier work first.** Grep the repo's notes, results, and `specs/` —
   past work is outside this session, and contradicting it unknowingly is the classic miss.
3. **Name the source classes before opening any**: package registries, other repos'
   implementations, official docs / specs, community reports, papers / standards. Pick
   the ones that could plausibly hold an answer; note which you skip and why.
4. **Sweep.** Read the sources — don't answer from memory. A blocked fetch is a reroute
   (curl with a browser UA, the JS bundle, a mirror, another class), not a stop.
5. **One row per candidate**: what it is, what it does differently, what constraint it
   assumes, what adopting it would cost here, and whether its numbers are the author's
   claim or our measurement.
6. **Verdict** — one line: adopt / borrow one piece / reject with reason / reframe the
   problem. "Nothing out there fits" is a valid verdict when the rows show why.
7. **Write it down:**
   - Feeding a design → `specs/NNN-<slug>/prior-art.md` (template below). Read
     `.specify/memory/constitution.md` first. Take `NNN` from the `specs/` index the way
     designit does, and add the index row so the number is reserved.
   - Anything else → the repo note that owns the subject, dated, following the repo
     README's routing if it has one. No owning note → chat only.

```markdown
---
status: ready
updated: YYYY-MM-DD
---
# Prior art — <question>

**Blocks:** <the decision this informs>

| Candidate | Source | Does differently | Assumes | Cost here | Claim / measured |
|---|---|---|---|---|---|

**Verdict:** <adopt | borrow | reject | reframe> — <one line why>
**Not searched:** <source classes skipped, and why>
```

## Constraints

- No design here — candidates and a verdict only. The design is `/designit`'s.
- An author's benchmark is the author's, never a measurement.
- Every row is sourced. A candidate you can't link is a guess — drop it.
- Don't pad the table. Three real candidates beat eight thin ones.

## Done criteria

- Question and blocked decision stated.
- Every row sourced and marked claim or measured; skipped source classes named.
- One-line verdict, written to `prior-art.md` or the owning note (or chat, if none).
