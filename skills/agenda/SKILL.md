---
name: agenda
description: Sweep every open erp task and open brief, propose fixes for rotted metadata, and hand back a ranked plan of at most five items for today. Trigger on:- agenda, what should I do today, plan my day, sweep my tasks, what's open, daily sweep.
disable-model-invocation: true
allowed-tools: mcp__erp-local__get_task_summary, mcp__erp-local__get_top_n, mcp__erp-local__get_upcoming, mcp__erp-local__list_tasks, mcp__erp-local__get_task, mcp__erp-local__list_open_comments, mcp__erp-local__update_task, mcp__erp-local__create_task_from_brief, mcp__brief-local__list_briefs, mcp__brief-local__get_brief
model: claude-sonnet-5
---

# Agenda

Every deferred follow-up, from any repo, lands in erp via `create_task` — usually
mid-flow, with a title and little else. Nothing else reads the store as a whole. This
does: once a day, it tidies the metadata and picks what today is for.

`resume` is the neighbour. It takes a topic and returns one thread to pick up, read-only.
This takes nothing and returns a day plan, and it writes metadata. Reach for `resume` when
you already know the system you're working on.

## When to use this

- Opening the day, or after a few days away from the task store.
- Skip when you already know today's one thing — go straight to `/resume <topic>`.

## Procedure

1. **Pull state in one batch** — `get_task_summary`, `get_top_n(10)`, `get_upcoming`,
   `list_tasks(statuses=[pending, in_progress, blocked])`, `list_open_comments`,
   `list_briefs`. If `erp-local` fails, say so and stop. Don't build an agenda from the
   briefs alone — it would look complete and not be.

2. **Hygiene audit — these six checks, no seventh:**

   | # | Check | Proposed fix |
   |---|---|---|
   | 1 | no `category` or no `thread` | infer from title/siblings; blank if unsure |
   | 2 | `in_progress` with no due date, or a past one | set a date, or ask |
   | 3 | `in_progress`, no update or comment for 7+ days | back to `pending`, or `blocked` with reason |
   | 4 | two open tasks with near-identical titles | name the pair; the user picks |
   | 5 | a tag every thread sibling carries but this one | add it |
   | 6 | a brief whose discussion has settled (decision recorded, nothing open) | `create_task_from_brief`; an unsettled brief stays a brief |

   Anything else you notice becomes one line under **Asides**, not an edit.

3. **Propose, then apply.** Show the edits as one numbered table: task id, check #,
   field, old → new. Apply only the rows the user confirms, via `update_task`
   (or `create_task_from_brief` for check 6).

4. **Build the agenda** — at most five items, ranked. Each one: task id, title, why today
   (overdue / due today / blocks another / brief in flight / open comment waiting), and
   the skill to invoke if one fits. Mark yesterday's leftovers as **carry-over** so they
   don't pass for new work. If more than five qualify, list the overflow by id on one
   line.

5. **Report** — counts first (open, overdue, edits proposed / applied), then the
   agenda, then Asides.

## Constraints

- Never close, cancel or delete a task, and never rewrite a title or description.
  Status changes stop at checks 2–3.
- No edit without a confirm. A check you're unsure of goes to the user as a question.
- The six checks are closed. A recurring aside is a `/notice` line, not a new check.
- Open briefs are read, never edited or completed — that belongs to `handoff` / `resume`.
- The agenda lives in the session. No file, no note.

## Done criteria

- All six checks run over every open task, with counts reported.
- Confirmed edits applied; unconfirmed ones listed as skipped.
- An agenda of ≤ 5 ranked items, each with a reason, or "nothing due — free day" stated
  outright.
