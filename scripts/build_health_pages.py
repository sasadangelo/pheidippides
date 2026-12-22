#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Build docs/salute.html and docs/nutrizione.html from the health and nutrition logs.

Salute (health): resting HR and HRV with their 7-day range, sleep, pain episodes.
Nutrizione (nutrition): weight and its trend, calories and macros of the logged days,
weekly averages, waist, the complete-diary trial and the habits.

Each page shows the health coach's latest commentary, read from
health-log/dashboard-commentary.md and nutrition-log/dashboard-commentary.md.
Style and chart helpers come from progress_template.html, so the pages look like progressi.html.

Usage:
    uv run ${CLAUDE_PLUGIN_ROOT}/scripts/build_health_pages.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
from build_progress import collect  # noqa: E402  (race days for the markers)

SCRIPTS = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS))
from pheidippides_athlete import athlete_root, fill_period_links, get, load_config  # noqa: E402

ROOT = athlete_root()
CONFIG = load_config()
SITE = ROOT / get(CONFIG, "site.dir", "docs")
HEALTH = ROOT / "health-log" / "daily-health.md"
PAIN = ROOT / "health-log" / "pain-log.md"
HEALTH_NOTES = ROOT / "health-log" / "dashboard-commentary.md"
SUMMARY = ROOT / "nutrition-log" / "nutrition-summary.md"
PROFILE = ROOT / "nutrition-log" / "nutrition-profile.json"
MEASURES = ROOT / "nutrition-log" / "measurements.md"
NUTRITION_NOTES = ROOT / "nutrition-log" / "dashboard-commentary.md"
PROGRESS_TEMPLATE = SCRIPTS / "progress_template.html"
PAGES = [
    (SCRIPTS / "health_template.html", SITE / "salute.html"),
    (SCRIPTS / "nutrition_template.html", SITE / "nutrizione.html"),
]
# From the athlete's .pheidippides/config.yml (`nutrition`): the last day when weigh-ins were often
# taken after the morning run (drawn hollow), and the start of the complete meal diary.
POST_RUN_WEIGH_INS_UNTIL = str(get(CONFIG, "nutrition.post_run_weigh_ins_until", "") or "")
DIARY_TRIAL_FROM = str(get(CONFIG, "nutrition.diary_trial_from", "") or "")


# ---------- markdown helpers ----------

def section(text: str, title: str) -> str:
    """Body of a '## title' section, up to the next '## ' heading."""
    m = re.search(rf"^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def table_rows(block: str) -> list[list[str]]:
    """Data rows of the markdown tables in a block (rows starting with a date)."""
    rows = []
    for line in block.splitlines():
        if re.match(r"^\|\s*\d{4}-\d{2}-\d{2}", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def num(text: str) -> float | None:
    """First number in a cell: '65 bpm' -> 65, '1.970 kcal' -> 1970, '76.2 kg' -> 76.2, 'N/A' -> None."""
    m = re.search(r"\d[\d.,]*", text)
    if not m or text.strip().upper().startswith("N/A"):
        return None
    raw = m.group(0)
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", raw):  # Italian thousands: 1.970
        raw = raw.replace(".", "")
    return float(raw.replace(",", "."))


def band(text: str) -> list[float] | None:
    m = re.match(r"\s*(\d+)-(\d+)", text)
    return [float(m.group(1)), float(m.group(2))] if m else None


def minutes(text: str) -> int | None:
    m = re.match(r"\s*(\d+)h\s*(\d+)m", text)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def inline(text: str) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"`(.+?)`", r"<code>\1</code>", out)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', out)


def md_html(text: str) -> str:
    """Tiny markdown: paragraphs, '- ' lists, '### ' headings, bold, code, links."""
    parts, items, para = [], [], []

    def flush() -> None:
        if para:
            parts.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            parts.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.strip().splitlines():
        s = line.strip()
        if not s:
            flush()
        elif s.startswith("### "):
            flush()
            parts.append(f"<h4>{inline(s[4:])}</h4>")
        elif s.startswith("- "):
            if para:
                flush()
            items.append(s[2:])
        elif items and line.startswith("  "):
            items[-1] += " " + s
        else:
            if items:
                flush()
            para.append(s)
    flush()
    return "\n".join(parts)


def commentary(path: Path) -> list[dict[str, str]]:
    """'## YYYY-MM-DD' entries, newest first: first paragraph visible, the rest folded."""
    if not path.exists():
        return []
    entries = []
    for m in re.finditer(r"^## (\d{4}-\d{2}-\d{2})\s*$(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"), re.M | re.S):
        body = m.group(2).strip()
        head, _, rest = body.partition("\n\n")
        entries.append({"date": m.group(1), "lead": md_html(head), "rest": md_html(rest) if rest.strip() else ""})
    return sorted(entries, key=lambda e: e["date"], reverse=True)


# ---------- data ----------

def races() -> list[dict[str, Any]]:
    return [{"d": a["date"], "name": a["name"]} for a in collect() if a.get("type") == "race"]


def health_data() -> dict[str, Any]:
    text = HEALTH.read_text(encoding="utf-8")
    recovery = [
        {"d": r[0], "rhr": num(r[1]), "rhrBand": band(r[2]), "hrv": num(r[3]), "hrvBand": band(r[4])}
        for r in table_rows(section(text, "Recovery"))
    ]
    sleep = [
        {"d": r[0], "total": minutes(r[1]), "deep": minutes(r[2]), "rem": minutes(r[3]), "score": num(r[4])}
        for r in table_rows(section(text, "Sleep"))
    ]
    pain = []
    for r in table_rows(PAIN.read_text(encoding="utf-8")):
        where = r[1]
        pain.append({
            "d": r[0],
            "site": re.split(r"\s+\(", where)[0].strip(),
            "where": where,
            "score": r[2],
            "light": r[6],
            "decision": r[7],
            "closed": "risolto" in r[2].lower(),  # an episode closes with a row "0, risolto"
        })
    return {"recovery": recovery, "sleep": sleep, "pain": pain}


def nutrition_data() -> dict[str, Any]:
    summary = SUMMARY.read_text(encoding="utf-8")
    days = []
    for r in table_rows(section(summary, "Sintesi giornaliera")):
        partial = "in corso" in r[9].lower() or "fino" in r[1].lower()
        days.append({
            "d": r[0], "kcal": num(r[1]), "target": num(r[2]), "p": num(r[4]), "c": num(r[5]), "f": num(r[6]),
            "garmin": r[7], "score": num(r[8]) if not partial else None, "state": r[9], "partial": partial,
        })
    weights = [
        {"d": r[0], "kg": num(r[1]), "afterRun": bool(POST_RUN_WEIGH_INS_UNTIL) and r[0] <= POST_RUN_WEIGH_INS_UNTIL}
        for r in table_rows(section(HEALTH.read_text(encoding="utf-8"), "Weight"))
        if num(r[1]) is not None
    ]
    waist = [{"d": r[0], "cm": num(r[1]), "note": r[2]} for r in table_rows(MEASURES.read_text(encoding="utf-8"))]
    trial = section(summary, f"Prova di diario completo (dal {DIARY_TRIAL_FROM})")
    return {
        "days": days,
        "weights": weights,
        "waist": waist,
        "profile": json.loads(PROFILE.read_text(encoding="utf-8")),
        "trialStart": DIARY_TRIAL_FROM,
        "trial": md_html(trial),
        "habits": md_html(section(summary, "Abitudini")),
    }


# ---------- page assembly ----------

# Styles of the dashboards (buttons, folds, coach box) on top of progress_template.html.
EXTRA_STYLE = """
.tiles { grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); }
.chart text { paint-order: stroke; stroke: var(--surface-1); stroke-width: 3px; stroke-linejoin: round; }
.btnbar { display: flex; flex-wrap: wrap; gap: 10px; margin: 16px 0 4px; }
.btn { display: inline-block; padding: 9px 16px; border-radius: 10px; border: 1.5px solid var(--s1); color: var(--s1); background: var(--surface-1); font-weight: 600; font-size: 14px; text-decoration: none; }
.btn:hover { background: var(--s1); color: var(--surface-1); }
details.more { margin-top: 6px; border-top: 1px solid var(--grid); padding-top: 6px; }
details.more > summary { cursor: pointer; font-size: 12.5px; font-weight: 600; color: var(--s1); list-style: none; padding: 2px 0; }
details.more > summary::-webkit-details-marker { display: none; }
details.more > summary::before { content: "▸ "; }
details.more[open] > summary::before { content: "▾ "; }
details.more.how { border-top: 0; margin: -8px 0 14px; padding-top: 0; }
details.more.how .lead { margin: 4px 0 0; font-size: 13.5px; }
.coach { background: var(--surface-1); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }
.coach .when { font-size: 12px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em; }
.coach p, .coach li { max-width: 80ch; }
.coach h4 { font-size: 13.5px; margin: 12px 0 2px; }
.coach ul { margin: 4px 0; padding-left: 20px; }
.prose { font-size: 13.5px; color: var(--text-primary); }
.prose ul { padding-left: 20px; margin: 6px 0; }
.prose p { max-width: 80ch; }
td.wrap { white-space: normal; min-width: 220px; text-align: left; }
"""

# Chart helpers shared by the two pages, on top of the progress_template.html ones.
EXTRA_JS = r"""
/* Time-scaled line with an optional range band, markers and a crosshair.
   opts: {points:[{d, y, lo, hi, hollow, tip}], color, height, refs:[{y,label}], markers:[{d,label}], yFmt, trend:{d0, y0, perDay}, dots} */
function timeLine(container, opts) {
  const { svg, w, h } = frame(container, opts.height || 220);
  const m = { l: 44, r: 14, t: 14, b: 26 };
  const pts = opts.points.filter(p => p.y != null).sort((a, b) => toDate(a.d) - toDate(b.d));
  if (!pts.length) return;
  const all = opts.points.map(p => toDate(p.d).getTime());
  let x0 = Math.min(...all), x1 = Math.max(...all);
  const padX = Math.max(86400000, (x1 - x0) * 0.02);
  x0 -= padX; x1 += padX;
  const ys = opts.points.flatMap(p => [p.y, p.lo, p.hi]).filter(v => v != null).concat((opts.refs || []).map(r => r.y));
  let ymin = Math.min(...ys), ymax = Math.max(...ys);
  const pad = (ymax - ymin) * 0.08 || 1;
  ymin -= pad; ymax += pad;
  const ticks = niceTicks(ymin, ymax, 4).filter(t => t >= ymin && t <= ymax);
  const x = t => m.l + (t - x0) / (x1 - x0) * (w - m.l - m.r);
  const y = v => m.t + (ymax - v) / (ymax - ymin) * (h - m.t - m.b);
  yAxis(svg, m, w, ticks, y, opts.yFmt || (v => v));
  el("line", { x1: m.l, x2: w - m.r, y1: h - m.b, y2: h - m.b, stroke: css("--axis") }, svg);
  const start = new Date(x0); start.setDate(1); start.setMonth(start.getMonth() + 1);
  for (let d = new Date(start); d.getTime() <= x1; d.setMonth(d.getMonth() + 1)) {
    const xx = x(d.getTime());
    el("line", { x1: xx, x2: xx, y1: h - m.b, y2: h - m.b + 4, stroke: css("--axis") }, svg);
    el("text", { x: xx, y: h - m.b + 16, "text-anchor": "middle" }, svg).textContent = "1 " + MONTHS[d.getMonth()];
  }
  const color = css(opts.color || "--s1");
  // range band, broken where the range is missing
  let run = [];
  const flushBand = () => {
    if (run.length > 1) {
      const top = run.map(p => `${x(toDate(p.d).getTime())} ${y(p.hi)}`), bot = run.slice().reverse().map(p => `${x(toDate(p.d).getTime())} ${y(p.lo)}`);
      el("path", { d: "M" + top.concat(bot).join(" L") + " Z", fill: color, opacity: 0.14 }, svg);
    }
    run = [];
  };
  for (const p of opts.points.slice().sort((a, b) => toDate(a.d) - toDate(b.d))) { if (p.lo != null && p.hi != null) run.push(p); else flushBand(); }
  flushBand();
  for (const r of opts.refs || []) {
    el("line", { x1: m.l, x2: w - m.r, y1: y(r.y), y2: y(r.y), stroke: css("--ref"), "stroke-width": 1.5, "stroke-dasharray": "5 4" }, svg);
    el("text", { x: w - m.r, y: y(r.y) - 5, "text-anchor": "end" }, svg).textContent = r.label;
  }
  for (const mk of opts.markers || []) {
    const xx = x(toDate(mk.d).getTime());
    if (xx < m.l || xx > w - m.r) continue;
    el("line", { x1: xx, x2: xx, y1: m.t, y2: h - m.b, stroke: css("--ref"), "stroke-width": 1, "stroke-dasharray": "2 3" }, svg);
    const nearEnd = xx > w - m.r - 70;
    el("text", { x: nearEnd ? xx - 3 : xx + 3, y: m.t + 8, "text-anchor": nearEnd ? "end" : "start" }, svg).textContent = mk.label;
  }
  if (opts.trend) {
    const t = opts.trend, dA = toDate(t.d0).getTime(), dB = x1 - padX;
    const yAt = ms => t.y0 + t.perDay * (ms - dA) / 86400000;
    el("line", { x1: x(dA), x2: x(dB), y1: y(yAt(dA)), y2: y(yAt(dB)), stroke: css("--text-secondary"), "stroke-width": 1.5, "stroke-dasharray": "6 4" }, svg);
  }
  if (opts.line !== false && pts.length > 1) {
    el("path", { d: pts.map((p, i) => (i ? "L" : "M") + x(toDate(p.d).getTime()) + " " + y(p.y)).join(" "), fill: "none", stroke: color, "stroke-width": 2, "stroke-linejoin": "round" }, svg);
  }
  const surface = css("--surface-1");
  if (opts.dots) for (const p of pts) {
    el("circle", { cx: x(toDate(p.d).getTime()), cy: y(p.y), r: 4.5, fill: p.hollow ? surface : color, stroke: p.hollow ? color : surface, "stroke-width": 2 }, svg);
  }
  // crosshair + tooltip on the nearest point
  const cross = el("line", { y1: m.t, y2: h - m.b, stroke: css("--axis"), "stroke-width": 1, visibility: "hidden" }, svg);
  const focus = el("circle", { r: 5.5, fill: color, stroke: surface, "stroke-width": 2, visibility: "hidden" }, svg);
  const hit = el("rect", { x: m.l, y: m.t, width: w - m.l - m.r, height: h - m.t - m.b, fill: "transparent" }, svg);
  const move = e => {
    const r = svg.getBoundingClientRect(), mx = e.clientX - r.left;
    let best = pts[0], bd = Infinity;
    for (const p of pts) { const dd = Math.abs(x(toDate(p.d).getTime()) - mx); if (dd < bd) { bd = dd; best = p; } }
    const cx = x(toDate(best.d).getTime());
    cross.setAttribute("x1", cx); cross.setAttribute("x2", cx); cross.setAttribute("visibility", "visible");
    focus.setAttribute("cx", cx); focus.setAttribute("cy", y(best.y)); focus.setAttribute("visibility", "visible");
    showTip(e, best.tip || `<b>${fmtDay(best.d)}</b><br>${best.y}`);
  };
  hit.addEventListener("pointermove", move);
  hit.addEventListener("pointerenter", move);
  hit.addEventListener("pointerleave", () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); focus.setAttribute("visibility", "hidden"); });
}

/* Grouped bars. series: [{name, color, values[]}] */
function groupBars(container, opts) {
  const { svg, w, h } = frame(container, opts.height || 220);
  const m = { l: 44, r: 10, t: 14, b: 26 };
  const n = opts.cats.length, k = opts.series.length;
  const vals = opts.series.flatMap(s => s.values).filter(v => v != null).concat((opts.refs || []).map(r => r.y));
  const top = niceTicks(0, Math.max(...vals) * 1.08, 4).slice(-1)[0];
  const ticks = niceTicks(0, top, 4).filter(t => t <= top);
  const y = v => m.t + (top - v) / top * (h - m.t - m.b);
  yAxis(svg, m, w, ticks, y, opts.yFmt || (v => v));
  const band = (w - m.l - m.r) / n;
  const bw = Math.min(16, (band * 0.8 - 2 * (k - 1)) / k);
  const labelEvery = Math.ceil(n / Math.max(1, Math.floor((w - m.l - m.r) / 52)));
  opts.cats.forEach((cat, i) => {
    const g = el("g", {}, svg);
    const left = m.l + band * i + band / 2 - (k * bw + (k - 1) * 2) / 2;
    opts.series.forEach((s, j) => {
      const v = s.values[i];
      if (v == null || v <= 0) return;
      const x0 = left + j * (bw + 2), yt = y(v), yb = y(0), r = Math.min(4, bw / 2, yb - yt);
      el("path", { d: `M${x0} ${yb} L${x0} ${yt + r} Q${x0} ${yt} ${x0 + r} ${yt} L${x0 + bw - r} ${yt} Q${x0 + bw} ${yt} ${x0 + bw} ${yt + r} L${x0 + bw} ${yb} Z`, fill: css(s.color) }, g);
    });
    if (i % labelEvery === 0) el("text", { x: m.l + band * i + band / 2, y: h - m.b + 16, "text-anchor": "middle" }, svg).textContent = cat;
    const hit = el("rect", { x: m.l + band * i, y: m.t, width: band, height: h - m.t - m.b, fill: "transparent" }, g);
    if (opts.tip) bindTip(hit, opts.tip(i));
  });
  el("line", { x1: m.l, x2: w - m.r, y1: h - m.b, y2: h - m.b, stroke: css("--axis") }, svg);
  for (const r of opts.refs || []) {
    el("line", { x1: m.l, x2: w - m.r, y1: y(r.y), y2: y(r.y), stroke: css("--ref"), "stroke-width": 1.5, "stroke-dasharray": "5 4" }, svg);
    el("text", { x: w - m.r, y: y(r.y) - 5, "text-anchor": "end" }, svg).textContent = r.label;
  }
}

function renderNotes(id, notes) {
  const box = document.getElementById(id);
  if (!notes.length) { box.innerHTML = "<p class='lead'>Nessun commento ancora.</p>"; return; }
  const [last, ...older] = notes;
  box.innerHTML = `<div class="when">Aggiornato al ${fmtDay(last.date)}</div>${last.lead}` +
    (last.rest ? `<details class="more"><summary>Tutto il commento</summary>${last.rest}</details>` : "") +
    (older.length ? `<details class="more"><summary>Aggiornamenti precedenti</summary>${older.map(o => `<div class="when">${fmtDay(o.date)}</div>${o.lead}${o.rest}`).join("")}</details>` : "");
}
const raceMarkers = () => DATA.races.map(r => ({ d: r.d, label: "gara" }));
const it = v => v == null ? "–" : String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
"""

def shared_parts() -> tuple[str, str]:
    """CSS and JS chart helpers of progress_template.html."""
    template = PROGRESS_TEMPLATE.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", template, re.S)
    helpers = re.search(r"/\* ---------- helpers ---------- \*/(.*?)/\* ---------- derived data ---------- \*/", template, re.S)
    if not style or not helpers:
        raise SystemExit("progress_template.html: style or helpers markers not found")
    return style.group(1) + EXTRA_STYLE, helpers.group(1) + EXTRA_JS


def main() -> None:
    style, helpers = shared_parts()
    common = {"generated": date.today().isoformat(), "races": races()}
    payloads = [
        {**common, **health_data(), "notes": commentary(HEALTH_NOTES)},
        {**common, **nutrition_data(), "notes": commentary(NUTRITION_NOTES)},
    ]
    for (template, output), data in zip(PAGES, payloads):
        page = template.read_text(encoding="utf-8")
        page = fill_period_links(page, CONFIG).replace("/*__STYLE__*/", style).replace("/*__HELPERS__*/", helpers)
        page = page.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
        output.write_text(page, encoding="utf-8")
        print(f"Wrote {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
