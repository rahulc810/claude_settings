#!/usr/bin/env python3
"""Render skills/ as a static HTML dashboard: one tile per skill, with usage stats.

Stats come from three places:
  - skills/<name>/SKILL.md      line count, description size, frontmatter flags
  - skills/README.md registry   kind, purpose, last-reviewed
  - ~/.claude/projects/**.jsonl fire counts (model Skill calls + user /commands)

Stdlib only. Safe to re-run; it overwrites one file.
Usage: skills_dashboard.py [--days N] [--out PATH]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
REGISTRY = SKILLS / "README.md"
TRANSCRIPTS = Path.home() / ".claude" / "projects"
DEFAULT_OUT = REPO / "dist" / "dashboard" / "skills.html"

SIZE_SMELL = 120          # authoring standard: ~120 lines is a size smell
REVIEW_STALE_DAYS = 60    # last-reviewed older than this gets flagged
WEEKS = 12                # sparkline width

CMD_RE = re.compile(r"<command-name>/?([^<\s]+)</command-name>")


# ---------- skill files ----------

def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    fm: dict[str, str] = {}
    key = None
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            fm[key] = "" if val in (">", "|", ">-", "|-") else val.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def git_dates(rel: str) -> tuple[str | None, str | None]:
    """(first, last) commit dates touching a path, or (None, None) if untracked."""
    try:
        out = subprocess.run(
            ["git", "-C", str(REPO), "log", "--format=%cs", "--", rel],
            capture_output=True, text=True, timeout=20, check=False,
        ).stdout.split()
    except (OSError, subprocess.TimeoutExpired):
        return None, None
    return (out[-1], out[0]) if out else (None, None)


def git_dirty(rel: str) -> bool:
    try:
        out = subprocess.run(
            ["git", "-C", str(REPO), "status", "--porcelain", "--", rel],
            capture_output=True, text=True, timeout=20, check=False,
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return False
    return bool(out.strip())


def load_skills() -> dict[str, dict]:
    skills = {}
    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        f = d / "SKILL.md"
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        fm = parse_frontmatter(text)
        first, last = git_dates(f"skills/{d.name}")
        mtime = date.fromtimestamp(f.stat().st_mtime).isoformat()
        skills[d.name] = {
            "name": d.name,
            "description": fm.get("description", ""),
            "explicit_only": fm.get("disable-model-invocation", "").lower() == "true",
            "model": fm.get("model", ""),
            "lines": text.count("\n") + 1,
            "desc_chars": len(fm.get("description", "")),
            "extra_files": sum(1 for p in d.rglob("*") if p.is_file() and p.name != "SKILL.md"),
            "created": first or mtime,
            "changed": last or mtime,
            "tracked": first is not None,
            "dirty": git_dirty(f"skills/{d.name}"),
        }
    return skills


def load_registry() -> dict[str, dict]:
    rows = {}
    if not REGISTRY.is_file():
        return rows
    for line in REGISTRY.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5 or cells[0] in ("name", "") or set(cells[0]) <= set("-: "):
            continue
        if "(agent)" in cells[0]:
            continue
        rows[cells[0]] = {"kind": cells[1], "purpose": cells[2],
                          "position": cells[3], "reviewed": cells[4]}
    return rows


# ---------- transcripts ----------

def count_fires(names: set[str]) -> dict[str, list[datetime]]:
    """Every invocation of a known skill: model Skill tool calls + user /commands.

    A plugin-prefixed name (anthropic-skills:crawl) counts toward the bare name.
    Messages are deduped by uuid, since resumed sessions can repeat history.
    """
    fires: dict[str, list[datetime]] = defaultdict(list)
    seen: set[str] = set()

    def norm(raw: str) -> str | None:
        n = raw.split(":")[-1]
        return n if n in names else None

    for f in TRANSCRIPTS.rglob("*.jsonl"):
        try:
            fh = f.open(encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                if '"Skill"' not in line and "command-name" not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                # api-request-blob lines and compact summaries replay history; skip them
                if d.get("type") not in ("user", "assistant") or d.get("isCompactSummary"):
                    continue
                uid = d.get("uuid")
                if uid:
                    if uid in seen:
                        continue
                    seen.add(uid)
                try:
                    ts = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00"))
                except (KeyError, ValueError, AttributeError):
                    continue
                content = (d.get("message") or {}).get("content")
                hits: list[str] = []
                if d["type"] == "assistant" and isinstance(content, list):
                    for c in content:
                        if c.get("type") == "tool_use" and c.get("name") == "Skill":
                            hits.append(str((c.get("input") or {}).get("skill", "")))
                elif d["type"] == "user":
                    texts = [content] if isinstance(content, str) else [
                        c.get("text", "") for c in content or [] if isinstance(c, dict)]
                    for t in texts:
                        hits += CMD_RE.findall(t or "")
                for h in hits:
                    n = norm(h)
                    if n:
                        fires[n].append(ts)
    return fires


# ---------- render ----------

def sparkline(weekly: list[int], peak: int) -> str:
    w, h, gap = 6, 22, 2
    bars = []
    for i, v in enumerate(weekly):
        bh = 0 if not peak else max(1 if v else 0, round(v / peak * h))
        bars.append(f'<rect x="{i * (w + gap)}" y="{h - bh}" width="{w}" height="{bh}" rx="1"/>')
    width = len(weekly) * (w + gap) - gap
    return (f'<svg class="spark" viewBox="0 0 {width} {h}" width="{width}" height="{h}" '
            f'aria-hidden="true">{"".join(bars)}</svg>')


def build(days: int) -> tuple[str, dict]:
    now = datetime.now(timezone.utc)
    today = now.date()
    skills = load_skills()
    registry = load_registry()
    fires = count_fires(set(skills))
    window_start = now - timedelta(days=days)
    files = list(TRANSCRIPTS.rglob("*.jsonl"))
    oldest = min((f.stat().st_mtime for f in files), default=now.timestamp())
    # sparkline spans what's actually retained, so empty weeks aren't fake zeros
    span_days = (now - datetime.fromtimestamp(oldest, timezone.utc)).days + 1
    weeks = max(1, min(WEEKS, -(-span_days // 7)))
    week0 = now - timedelta(weeks=weeks)

    tiles = []
    for name, s in skills.items():
        r = registry.get(name, {})
        ts = sorted(fires.get(name, []))
        recent = [t for t in ts if t >= window_start]
        weekly = [0] * weeks
        for t in ts:
            if t >= week0:
                weekly[min(weeks - 1, int((t - week0).days // 7))] += 1
        created = date.fromisoformat(s["created"])
        age = (today - created).days
        flags = []
        if not r:
            flags.append(("warn", "not in registry"))
        if s["lines"] > SIZE_SMELL:
            flags.append(("warn", f"{s['lines']} lines"))
        if r.get("reviewed"):
            try:
                if (today - date.fromisoformat(r["reviewed"])).days > REVIEW_STALE_DAYS:
                    flags.append(("info", "review stale"))
            except ValueError:
                pass
        if not recent:
            # age guard: a zero over a window the skill didn't exist for is not a finding
            flags.append(("info", f"new ({age}d)") if age < days else ("bad", f"0 fires / {days}d"))
        if not s["tracked"]:
            flags.append(("info", "uncommitted"))
        elif s["dirty"]:
            flags.append(("info", "local edits"))
        tiles.append({
            **s, **r, "kind": r.get("kind", "unregistered"),
            "total": len(ts), "recent": len(recent), "weekly": weekly,
            "last_fired": ts[-1].date().isoformat() if ts else "",
            "age": age, "flags": flags,
        })

    peak = max((max(t["weekly"]) for t in tiles), default=0)
    orphans = sorted(set(registry) - set(skills))
    summary = {
        "weeks": weeks,
        "oldest": date.fromtimestamp(oldest).isoformat(),
        "skills": len(tiles),
        "fires": sum(t["recent"] for t in tiles),
        "idle": sum(1 for t in tiles if t["recent"] == 0 and t["age"] >= days),
        "oversize": sum(1 for t in tiles if t["lines"] > SIZE_SMELL),
        "desc_chars": sum(t["desc_chars"] for t in tiles if not t["explicit_only"]),
        "orphans": orphans,
        "sessions": len(files),
    }
    return render(tiles, summary, days, peak, now), summary


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def render(tiles, summary, days, peak, now) -> str:
    kinds = sorted({t["kind"] for t in tiles})
    cards = []
    for t in tiles:
        flags = "".join(f'<span class="flag {c}">{esc(x)}</span>' for c, x in t["flags"])
        purpose = t.get("purpose") or t["description"].split("Trigger on")[0]
        purpose = purpose.strip()
        if len(purpose) > 140:
            purpose = purpose[:purpose.rfind(" ", 0, 137)] + "…"
        invoke = "explicit only" if t["explicit_only"] else "model + user"
        cards.append(f"""
<article class="tile" data-kind="{esc(t['kind'])}" data-name="{esc(t['name'])}"
  data-recent="{t['recent']}" data-total="{t['total']}" data-lines="{t['lines']}"
  data-changed="{esc(t['changed'])}" data-last="{esc(t['last_fired'])}">
  <header><h2>{esc(t['name'])}</h2><span class="kind k-{esc(t['kind'])}">{esc(t['kind'])}</span></header>
  <p class="purpose">{esc(purpose.strip())}</p>
  <div class="usage">
    <div><b>{t['recent']}</b><small>fires / {days}d</small></div>
    <div><b>{t['total']}</b><small>retained</small></div>
    <span title="fires per week, last {summary['weeks']} weeks">{sparkline(t['weekly'], peak)}</span>
  </div>
  <dl>
    <dt>last fired</dt><dd>{esc(t['last_fired'] or '—')}</dd>
    <dt>lines</dt><dd>{t['lines']}{f" + {t['extra_files']} files" if t['extra_files'] else ""}</dd>
    <dt>description</dt><dd>{t['desc_chars']} chars · {invoke}</dd>
    <dt>changed</dt><dd>{esc(t['changed'])}</dd>
    <dt>reviewed</dt><dd>{esc(t.get('reviewed') or '—')}</dd>
    <dt>position</dt><dd>{esc(t.get('position') or '—')}</dd>
  </dl>
  <footer>{flags}</footer>
</article>""")
    kind_buttons = "".join(f'<button data-k="{esc(k)}">{esc(k)}</button>' for k in kinds)
    orphans = (f'<p class="orphans">Registry rows with no skill dir: {esc(", ".join(summary["orphans"]))}</p>'
               if summary["orphans"] else "")
    stamp = now.astimezone().strftime("%Y-%m-%d %H:%M")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skills Dashboard</title>
<style>
:root{{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1b;--mute:#6b6a65;--line:#e3e1db;--accent:#3b6ea5;
--warn:#a8650b;--warn-bg:#fbf0de;--bad:#a83232;--bad-bg:#f8e3e3;--info:#4f5d6e;--info-bg:#e9edf2;
--core:#2e6b4f;--overlay:#6a4c93;--utility:#3b6ea5;--unregistered:#a83232}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#151514;--card:#1f1f1d;--ink:#ecebe7;
--mute:#9d9b94;--line:#33322f;--accent:#7fa8d6;--warn:#e3a54f;--warn-bg:#3a2c16;--bad:#e27b7b;--bad-bg:#3a1d1d;
--info:#aab6c4;--info-bg:#262c33;--core:#6cc29a;--overlay:#b49be0;--utility:#7fa8d6;--unregistered:#e27b7b}}}}
:root[data-theme="dark"]{{--bg:#151514;--card:#1f1f1d;--ink:#ecebe7;--mute:#9d9b94;--line:#33322f;--accent:#7fa8d6;
--warn:#e3a54f;--warn-bg:#3a2c16;--bad:#e27b7b;--bad-bg:#3a1d1d;--info:#aab6c4;--info-bg:#262c33;
--core:#6cc29a;--overlay:#b49be0;--utility:#7fa8d6;--unregistered:#e27b7b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1280px;margin:0 auto;padding:24px 16px 48px}}
h1{{font-size:22px;margin:0 0 4px}} .sub{{color:var(--mute);margin:0 0 20px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:18px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.stat b{{display:block;font-size:24px;font-variant-numeric:tabular-nums}} .stat small{{color:var(--mute)}}
.bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:16px}}
.bar input,.bar select,.bar button{{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);
border-radius:8px;padding:6px 10px}}
.bar input{{flex:1 1 180px;min-width:0}} .bar button.on{{border-color:var(--accent);color:var(--accent)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}}
.tile{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:10px}}
.tile header{{display:flex;justify-content:space-between;align-items:baseline;gap:8px}}
.tile h2{{font-size:16px;margin:0;font-family:ui-monospace,Menlo,monospace}}
.kind{{font-size:11px;text-transform:uppercase;letter-spacing:.05em;font-weight:600}}
.k-core{{color:var(--core)}} .k-overlay{{color:var(--overlay)}} .k-utility{{color:var(--utility)}} .k-unregistered{{color:var(--unregistered)}}
.purpose{{margin:0;color:var(--mute);min-height:2.9em}}
.usage{{display:flex;align-items:flex-end;gap:16px}} .usage b{{display:block;font-size:20px;font-variant-numeric:tabular-nums}}
.usage small{{color:var(--mute);font-size:11px}} .usage>span{{margin-left:auto}} .spark{{display:block;fill:var(--accent)}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin:0;font-size:12px}}
dt{{color:var(--mute)}} dd{{margin:0;font-variant-numeric:tabular-nums}}
footer{{display:flex;flex-wrap:wrap;gap:6px;margin-top:auto}}
.flag{{font-size:11px;border-radius:999px;padding:2px 8px}}
.flag.warn{{color:var(--warn);background:var(--warn-bg)}} .flag.bad{{color:var(--bad);background:var(--bad-bg)}}
.flag.info{{color:var(--info);background:var(--info-bg)}}
.orphans{{color:var(--bad)}} .hidden{{display:none}}
</style></head><body><main>
<h1>Skills</h1>
<p class="sub">Generated {esc(stamp)} · fire counts from {summary['sessions']} transcripts retained since {esc(summary['oldest'])} · window {days}d</p>
<section class="stats">
  <div class="stat"><b>{summary['skills']}</b><small>skills</small></div>
  <div class="stat"><b>{summary['fires']}</b><small>fires in {days}d</small></div>
  <div class="stat"><b>{summary['idle']}</b><small>idle {days}d (age-guarded)</small></div>
  <div class="stat"><b>{summary['oversize']}</b><small>over {SIZE_SMELL} lines</small></div>
  <div class="stat"><b>{summary['desc_chars']:,}</b><small>chars of model-visible descriptions</small></div>
</section>
{orphans}
<div class="bar">
  <input id="q" type="search" placeholder="Filter by name or purpose">
  <button data-k="" class="on">all</button>{kind_buttons}
  <select id="sort">
    <option value="recent">sort: fires ({days}d)</option><option value="total">sort: fires (retained)</option>
    <option value="last">sort: last fired</option><option value="changed">sort: last changed</option>
    <option value="lines">sort: lines</option><option value="name">sort: name</option>
  </select>
</div>
<section class="grid" id="grid">{''.join(cards)}</section>
</main>
<script>
(() => {{
  const grid = document.getElementById('grid'), q = document.getElementById('q'), sort = document.getElementById('sort');
  const tiles = [...grid.children]; let kind = '';
  const apply = () => {{
    const term = q.value.trim().toLowerCase(), key = sort.value;
    tiles.forEach(t => t.classList.toggle('hidden',
      (kind && t.dataset.kind !== kind) || (term && !t.textContent.toLowerCase().includes(term))));
    const num = k => (a, b) => b.dataset[k] - a.dataset[k] || a.dataset.name.localeCompare(b.dataset.name);
    const str = k => (a, b) => (b.dataset[k] || '').localeCompare(a.dataset[k] || '') || a.dataset.name.localeCompare(b.dataset.name);
    const cmp = key === 'name' ? (a, b) => a.dataset.name.localeCompare(b.dataset.name)
      : (key === 'last' || key === 'changed') ? str(key) : num(key);
    tiles.sort(cmp).forEach(t => grid.appendChild(t));
  }};
  document.querySelectorAll('.bar button').forEach(b => b.onclick = () => {{
    kind = b.dataset.k; document.querySelectorAll('.bar button').forEach(x => x.classList.toggle('on', x === b)); apply();
  }});
  q.oninput = apply; sort.onchange = apply; apply();
}})();
</script></body></html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--days", type=int, default=30, help="usage window in days (default 30)")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args()
    page, s = build(a.days)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page, encoding="utf-8")
    print(f"wrote {a.out}")
    if s["oldest"] > (date.today() - timedelta(days=a.days - 2)).isoformat():
        print(f"note: transcripts only go back to {s['oldest']}; a {a.days}d window is truncated")
    print(f"{s['skills']} skills · {s['fires']} fires/{a.days}d · {s['idle']} idle · "
          f"{s['oversize']} oversize · {s['sessions']} transcripts")
    if s["orphans"]:
        print("registry rows without a skill dir:", ", ".join(s["orphans"]))


if __name__ == "__main__":
    main()
