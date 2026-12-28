---
name: problem-solving
description: Work a hard problem with a fixed heuristic toolkit and record it in the 10-field Recording format. Explicit invocation only. Trigger on:- problem-solving, work through this problem, this is hard, I'm stuck, write up the problem, record the solution.
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash
---

# Problem Solving

## When to use this

- Stuck mid-problem, or need to record a solved one → `/problem-solving`.
- Reconstructing a debug session that already ended → `/postmortem`.

## Procedure

1. Read `method.md` in this skill's directory.
2. Think using its Why / Tools / Steps sections.
3. Output only its Recording section, headings exactly as written.

## Constraints

- `method.md` is the only source of truth. Do not restate or paraphrase it here.
- Keep every field to one line. Unused field -> "n/a".
- If `method.md` can't be read, say so and stop. Do not work from memory.

## Done criteria

- Recording section output, every field one line or "n/a".
