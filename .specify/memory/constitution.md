# Constitution

The pipeline's always-on rules. Every core skill reads this file as its first
Procedure step. Keep it under 70 lines — it loads on every skill run.

## Artifact ledger

The pipeline is a DAG the human walks. A skill starts when its input artifact exists at a
ready status, regardless of what ran last; to send work backward, drop the upstream
artifact's status and re-invoke its skill. One stage may hold several skills (review =
code-review, optionally improve / security-review).

| Artifact | Producer | Ready at | Consumed by |
|---|---|---|---|
| `CODEBASE.md`                | crawl          | fresh      | any skill |
| `specs/NNN-<slug>/prior-art.md` | scout       | `ready`    | designit |
| `specs/NNN-<slug>/spec.md`   | designit       | `accepted` | plan-doc |
| `specs/NNN-<slug>/plan.md`   | plan-doc       | `authored` | implement, code-review |
| `specs/NNN-<slug>/review.md` | code-review    | `open` / `closed` | resolve-review / finalize |
| `specs/NNN-<slug>/gates/*`   | any skill      | `answered` | the skill that parked |

Every artifact opens with `status:` and `updated:` (YYYY-MM-DD). Status vocabularies:

- spec:   `draft` → `accepted` → `superseded` · prior-art: `draft` → `ready`
- plan:   `authored` → `implemented` → `superseded` → `abandoned`
- review: `open` → `worked-on` → `closed` · gate: `awaiting-input` → `answered` → `consumed`

## Kickback

A downstream skill finds an upstream flaw — minor: edit the upstream artifact in place,
revert its status (`accepted`→`draft`; a plan stays `authored`), bump `updated:`,
re-invoke its skill. Fundamental: the upstream skill writes NNN+1 that `supersedes` NNN.

## Item-execution loop

`implement` and `resolve-review` share this. Work the list (plan Steps / review Findings)
one item at a time: state the change in a sentence, apply it, run its Verify, take the next.
If an item is bigger or wronger than written, stop — don't guess or widen scope: flag it, or
park a gate. End with a per-item summary: done / skipped-with-reason / deferred.

## Gate protocol

A skill needing a human decision writes `specs/NNN-<slug>/gates/NNN-<gate>.md`
(`status: awaiting-input`) and stops; it resumes on `answered`, acts on `response:`, then
sets `consumed`. Interactive skills (designit, plan-doc, grill) get the answer in-session;
long-running ones (implement, resolve-review) actually park.

## Document shape

Any artifact over ~150 lines opens with a `## Map` — its own headings, in order, with line
counts — after frontmatter and title, below `## TLDR`. Regenerate it when you restructure.

Prefer a diagram to a paragraph where the content is a structure. Prose that enumerates
relationships ("depends on step 3", "then calls X") is a diagram written the long way.

- **Mermaid is the default** — one block near the top, not per section. It diffs, renders
  in the wiki, and a later *agent* can read it, so machine-consumed artifacts
  (`CODEBASE.md`, plans, specs) stay mermaid regardless.
- **Native Excalidraw** only when an element must carry more than topology — magnitude,
  proportion, several categories, or a position that means something; mermaid degrades those
  into label text. Producer is `/schematic --excalidraw` (`skills/schematic/excalidraw.md`).
  Never hand-roll it elsewhere or keep both forms of one subject.

## Hard rules

1. No skill invokes another. The human — later, the orchestrator — drives every transition.
2. Files are canonical. Stores (MCP: brief, erp, wiki) are a mirror-only projection,
   except `specs/*/gates/*`, which the bridge may write back to.
3. An artifact at its path with a ready `status:` is the only "produced" signal.
4. An erp task is settled: decided, and to be acted on later. A brief is not settled:
   a discussion still in progress.
