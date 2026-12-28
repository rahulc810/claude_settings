---
name: learning
description: Learn a topic with a fixed six-phase method (before, understand, organize, hooks, retain, check) and record it as structured notes. Explicit invocation only. Trigger on:- learning, help me learn X, study notes on X, make notes on, I want to understand X.
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash, WebFetch, WebSearch
---

# Learning

## When to use this

- Learning a topic yourself, notes as output → `/learning`.
- Writing a lesson for someone else (page, card, worksheet) → `/lesson`.
- Working a hard problem rather than a topic → `/problem-solving`.

## Procedure

1. Read `method.md` in this skill's directory.
2. Before explaining, ask the user one guess-first question (phase 1) and wait.
3. Work through phases 2-6 with the user. Keep the user doing the deriving
   and predicting; give the answer only after their attempt.
4. Draw field 7 as a native `.excalidraw` file next to the notes (cwd if none),
   using the mechanics in `../schematic/excalidraw.md`. One idea, under ~25 elements.
5. Output only its Recording section, headings exactly as written.

## Constraints

- `method.md` is the only source of truth. Do not restate or paraphrase it here.
- Field 11 and 12 record the user's guesses, not yours. Not attempted -> "n/a".
- Fact-check every date, name and etymology before writing it. Unsure -> say so
  in the field or cut it.
- If `method.md` can't be read, say so and stop. Do not work from memory.

## Done criteria

- Recording section output, every field filled or "n/a".
- Revisit dates are real dates computed from today.
