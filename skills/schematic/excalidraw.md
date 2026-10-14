# Native Excalidraw mode (`--excalidraw`)

Mechanics only. The discipline lives in `SKILL.md`; this is how the file gets made.

## When this mode, not mermaid

Mermaid holds graphs: nodes, edges, containment, sequence. It encodes exactly one
dimension — topology. Every other dimension of a fact degrades into text inside a label,
which is a table pretending to be a picture. Reach for native Excalidraw when the subject
carries more than topology:

- **magnitude or proportion** — a 100M partition and a 931G one are the same box in
  mermaid. Size, share of a total, used-vs-free, capacity: draw it to scale or the reader
  learns nothing the table did not already say. This is the most common case.
- **several categories at once** — device class, filesystem, backup status and free space
  on the same element. Mermaid gives you the label; Excalidraw gives you fill, stroke,
  position and area to carry them separately.
- **absolute placement that carries meaning** — bay 3 is physically below bay 2; port 1 is
  the leftmost socket
- **a region that overlaps existing shapes** — a vdev spanning two of five bays, a VLAN
  covering three of eight hosts
- **annotation as a first-class layer** — a callout pinned to empty space, a "planned, not
  built" marker

If none of those apply, mermaid is the better artifact: it renders in the wiki, it diffs,
and a future session can read it.

## Grid discipline

The model owns layout here — there is no dagre. Place on a declared grid and say the
pitch in the doc, so an edit lands predictably:

- rows at a fixed pitch (90 px works for a 60 px-tall box)
- columns at a fixed pitch (240 px for a labelled box)
- containers offset 10-15 px outside what they contain
- overlay zones at `fillStyle:'hachure'` with `opacity: 30` — a solid or dense zone hides
  the labels underneath it, which was the one visible flaw in the 2026-09-05 probe

Past ~25 elements, stop and reconsider whether the picture is really one subject.

## Skeleton shape

Emit `ExcalidrawElementSkeleton[]` — never raw elements. `convertToExcalidrawElements()`
fills in `seed`, `version`, `versionNonce`, `boundElements`, text containers and bindings.

```js
{ type:'rectangle', id:'bay0', x:60, y:80, width:240, height:60,
  backgroundColor:'#d3f9d8', fillStyle:'solid', strokeColor:'#343a40',
  label:{ text:'bay0 · nvme0n1 · 1.8T', fontSize:16 } }
{ type:'arrow', x:330, y:120, points:[[0,0],[-40,0]], end:{ id:'vdev' } }
{ type:'ellipse', id:'note', x:330, y:330, width:190, height:80,
  backgroundColor:'#fff3bf', fillStyle:'solid', label:{ text:'2 bays free', fontSize:14 } }
```

Types available: `rectangle`, `ellipse`, `diamond`, `arrow`, `line`, `text`, `frame`.

## Render recipe

`harness.html` in this directory loads the packages from `esm.sh` and exposes the
conversion. It is not served from `file:` — Playwright blocks that protocol.

1. `nohup timeout 300 python3 -m http.server <port> --bind 127.0.0.1 -d <dir> &`
2. navigate the Playwright browser to `http://127.0.0.1:<port>/harness.html`
3. pass the skeleton in, take back `.excalidraw` JSON and an SVG
4. **write both to files from inside the page or via a saved evaluate result** — never
   return the SVG through the conversation; a 17-element drawing is ~15 KB of context
5. kill the server by PID from `ss -ltnp`, and report that you did

**Verify the render in the Playwright browser, never by rasterizing the `.svg` with
ImageMagick/librsvg.** Confirmed 2026-09-06: the subsetting worker is blocked by CORS
from the `esm.sh` origin, which falls back to main-thread subsetting — silently
reproducible, not a race — and that fallback drops ASCII digit glyphs from the embedded
woff2. The SVG's text nodes hold the correct digits throughout; only the embedded font's
glyph table is short, so any renderer that actually uses the embedded `@font-face` (a
real browser, this harness's own page) shows every digit, and any renderer that doesn't
(librsvg) blanks them out. `exportEmbedFonts:false` does not fix it — some code path still
embeds one `@font-face` regardless. Take a full-page Playwright screenshot of the loaded
harness page and read that back as the sanity check; it is the same render path a wiki
viewer will actually use.

## Limitations, stated

- **Needs network.** The packages come from `esm.sh` at run time. Offline, this mode
  fails — fall back to mermaid. Single-file vendoring is not possible without a bundler.
- **`parseMermaidToExcalidraw` cannot do subgraphs.** Verified 2026-09-05 in real headless
  Chromium, `@excalidraw/mermaid-to-excalidraw@2.2.2`: `Error: SubGraph element not found`,
  output degrades to one `type:"image"` element. Do not build a mermaid→excalidraw
  conversion step on it.
- **The `.excalidraw` file does not render in the wiki.** It is an attachment, not the doc.

## If esm.sh goes away

Assessed 2026-09-05, deliberately not built — the current path is free and works. The
exposure is esm.sh, *not* Excalidraw: `@excalidraw/excalidraw@0.18.1` is published MIT and
stays MIT, and excalidraw.com is not in this path at all. In order of effort:

1. **Every past diagram is already safe.** Each run writes an `.svg` beside the
   `.excalidraw`. The SVG depends on nothing and stays viewable forever.
2. **Build the library locally.** Clone `excalidraw/excalidraw`, one throwaway
   `npm install` + build in a scratch dir, keep the bundled JS, delete `node_modules`,
   point `harness.html` at the file instead of the CDN. Excalidraw is a static SPA, so
   there is no server to run — npm is build-time only.
3. **Write the format directly.** The skeleton→element step is mechanical: constants and
   counters (`angle`, `groupIds`, `index`, `isDeleted`, `opacity`, `roughness`, `seed`,
   `version`, `versionNonce`, `boundElements`). The hand-drawn look is *not* lost —
   `roughness` + `seed` are stored in the file and roughjs regenerates the strokes at
   render time. What this cannot do is measure text: bound labels inside shapes need real
   font metrics (a 3-line label measured 134.73px wide), so place standalone text at
   explicit coordinates instead. Headless SVG export is lost with this option.
