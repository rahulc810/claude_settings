---
name: sift
description: Triage the untriaged digests in an inbox dir into a findings queue, then retire them to the attic. Trigger on:- sift, sift the feed, go through the new digests, anything interesting in the feed, triage the inbox.
argument-hint: "(optional) inbox dir — default local-llm/feed"
disable-model-invocation: true
allowed-tools: Read, Edit, Bash, Grep, Glob
model: claude-sonnet-5
---

# Sift

A script fetches posts into dated digests; most are noise for this house. This reads the
digests nobody has triaged, keeps what bears on *our* hardware, models and open questions,
and moves the digests out of the way. Procedure lives here; relevance lives in the repo.

## When to use this

- An inbox dir holds dated `*.md` digests and the repo has a findings queue.
- Skip for one-off material — that is `/distill`, which writes nothing.

## Procedure

1. **Orient.** Inbox = the argument, else `local-llm/feed`. Read the repo `README.md`
   (where knowledge lives, **Open questions**, hardware), the queue file it names
   (`notes/findings-queue.md`: row format, sections, existing rows = the dedupe set), and
   `notes/hardware.md` if present. These are the relevance filter; never hardcode them here.
2. **Find the untriaged.** Every `*.md` still in the inbox dir is untriaged — triaged
   digests are moved out, so the directory is the marker. Ignore `seen.json` (the
   fetcher's). If a digest's items already appear as queue rows, say so and skip the
   re-reading, but still retire it.
3. **Read each digest in full.** Keep an item only if it touches hardware we have or have
   ordered, a model or engine on the fleet map, or a listed open question. Otherwise it is
   noise, however interesting.
4. **Write one queue row per keeper**, in the queue's own format: title, feed date, what it
   is, why it matters to us, the script that would verify it. An author's benchmark or
   claim is the author's, never a measurement. Skip duplicates of existing rows; extend a
   row if the item adds a fact.
5. **Place by state**, not by arrival: To try / Park until <event> / Maybe / Housekeeping.
   Anything resolved by new information gets ticked or noted, not re-added.
6. **Retire.** `mv` each triaged digest to `<parent>/attic/feed/`. Move, never delete —
   the inbox is untracked in git, so a delete is unrecoverable.
7. **Report** counts only: digests read, posts scanned, rows added, dropped as noise.

## Constraints

- Relevance criteria come from the repo, not this file.
- Writes only the queue file and moves digests. No note, fleet map or measurement edits;
  the human drives those from the queue.
- Never delete. Never touch `seen.json`.
- A digest being appended to today may be partly read; move it anyway — the fetcher starts
  a fresh file, and `seen.json` stops repeats.

## Done criteria

- Inbox dir holds no digest that was read.
- Every keeper is a queue row or an edit to one; none is a duplicate.
- Counts reported.
