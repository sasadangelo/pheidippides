"""Build docs/piano-p1.html: the current plan week by week, with what was done.

For every plan week (titles and planned km from training-plan.md) it shows the
activities actually run with the athlete's notes (from training-log/week-N.md),
the coach's session reviews and the concise weekly review (both from the
``## Coach Review`` section of the week file). Plan week SX lives in
training-log/week-(X+1).md (the sync numbering starts one week earlier).

Usage:
    python .claude/scripts/build_plan_page.py
"""

from __future__ import annotations

import html
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "training-log"
PLAN = ROOT / "training-plan.md"
TEMPLATE = Path(__file__).with_name("progress_template.html")
OUTPUT = ROOT / "docs" / "piano-p1.html"
sys.path.insert(0, str(Path(__file__).parent))
from build_progress import classify as classify_progress  # noqa: E402


def classify(name: str) -> str:
    """Session type as in progressi.html, but a shakeout is a planned session of its own."""
    return "shakeout" if "shakeout" in name.lower() else classify_progress(name)

REPO_URL = "https://github.com/sasadangelo/running-coach-ai/blob/main/"

REVIEW_LABELS = {
    "Planned": "Piano",
    "Done": "Fatto",
    "Context": "Contesto",
    "Athlete": "Atleta",
    "Verdict": "Verdetto",
    "Next": "Prossima",
    "Planned vs done": "Piano e fatto",
    "Load and recovery": "Carico e recupero",
    "Adapt": "Modifiche",
    "Next week": "Prossima settimana",
}
MONTHS = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


@dataclass
class Activity:
    """One activity of a training-log week file."""

    day: date
    name: str
    fields: dict[str, str]


@dataclass
class Week:
    """One plan week with its log data."""

    number: int
    title: str
    plan_md: str
    done: bool
    activities: list[Activity] = field(default_factory=list)
    session_reviews: dict[str, list[str]] = field(default_factory=dict)
    week_review: list[str] = field(default_factory=list)
    log_range: str = ""


def inline(text: str) -> str:
    """Render inline markdown (bold, italics, links) as escaped HTML."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", out)

    def link(match: re.Match[str]) -> str:
        label, target = match.group(1), match.group(2)
        if not target.startswith("http"):
            target = REPO_URL + target
        return f'<a href="{target}">{label}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, out)


def parse_plan() -> tuple[str, dict[int, str], list[Week]]:
    """Return the plan status line, the phase of each week and the weeks."""
    text = PLAN.read_text()
    status = re.search(r"^\*\*Stato:\*\*\s*(.+)$", text, re.M)
    phases: dict[int, str] = {}
    for row in re.findall(r"^\|[^|]+\|\s*(S\d+(?:-S\d+)?)[^|]*\|\s*\*\*(\w)\*\*\s*—\s*([^|]+)\|", text, re.M):
        span, letter, name = row
        bounds = [int(n) for n in re.findall(r"\d+", span)]
        for n in range(bounds[0], bounds[-1] + 1):
            phases[n] = f"{letter} · {name.strip()}"
    weeks = []
    pattern = re.compile(r"^### (✅ )?Settimana (\d+)(.*)$", re.M)
    matches = list(pattern.finditer(text))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[match.end():end]
        body = re.split(r"^(?:---|## )", body, maxsplit=1, flags=re.M)[0]
        title = re.sub(r"\s*·\s*Fase \w+\s*$", "", match.group(3)).strip(" —")
        weeks.append(Week(int(match.group(2)), title, body.strip(), bool(match.group(1))))
    return (status.group(1) if status else ""), phases, weeks


def parse_log(week: Week) -> None:
    """Fill the week with activities and reviews from its training-log file."""
    path = LOG_DIR / f"week-{week.number + 1}.md"
    if not path.exists():
        return
    text = path.read_text()
    head = re.search(r"Training Log: (\S+) to (\S+)", text)
    if head:
        week.log_range = f"{short_date(date.fromisoformat(head.group(1)))} - {short_date(date.fromisoformat(head.group(2)))}"
    main, _, review = text.partition("## Coach Review")
    for block in re.split(r"^### ", main, flags=re.M)[1:]:
        first = block.splitlines()[0]
        match = re.match(r"(\d{4}-\d{2}-\d{2})[ \d:]*-\s*(.+)$", first)
        if not match:
            continue
        fields = dict(re.findall(r"^\*\*([^*]+)\*\*:\s*(.+)$", block, re.M))
        week.activities.append(Activity(date.fromisoformat(match.group(1)), match.group(2).strip(), fields))
    week.activities.sort(key=lambda a: a.day)
    for block in re.split(r"^### ", review, flags=re.M)[1:]:
        heading, _, body = block.partition("\n")
        lines = [ln[2:].strip() for ln in body.splitlines() if ln.startswith("- ")]
        if heading.lower().startswith("week review"):
            week.week_review = lines
        else:
            day = re.match(r"(\d{4}-\d{2}-\d{2})", heading)
            if day:
                week.session_reviews[day.group(1)] = lines


def short_date(day: date) -> str:
    return f"{day.day} {MONTHS[day.month - 1]}"


def run_km(week: Week) -> float:
    total = 0.0
    for act in week.activities:
        if act.fields.get("Type", "Run") != "Run":
            continue
        km = re.match(r"([\d.]+)", act.fields.get("Distance", ""))
        total += float(km.group(1)) if km else 0.0
    return total


def review_items(lines: list[str]) -> str:
    """Render review bullets, translating the template labels to Italian."""
    items = []
    for line in lines:
        label = re.match(r"\*\*([\w ]+):\*\*\s*(.*)", line)
        if label and label.group(1) in REVIEW_LABELS:
            line = f"**{REVIEW_LABELS[label.group(1)]}:** {label.group(2)}"
        items.append(f"<li>{inline(line)}</li>")
    return "".join(items)


SESSION_KINDS = {
    "intervals": ("Ripetute", "k-int"),
    "tempo": ("Tempo", "k-tempo"),
    "long": ("Lungo", "k-long"),
    "easy": ("Facile", "k-easy"),
    "race": ("Gara", "k-race"),
    "shakeout": ("Shakeout", "k-easy"),
}
FEELING = {"Forte": "f-good", "Molto forte": "f-good", "Normale": "f-mid", "Debole": "f-low", "Molto debole": "f-low"}


def stat(value: str, label: str) -> str:
    return f'<div class="st"><b>{html.escape(value)}</b><span>{label}</span></div>'


def render_activity(act: Activity, review: list[str] | None) -> str:
    """A session card: type, key numbers, the athlete's note and the coach's verdict."""
    f = act.fields
    label, css = SESSION_KINDS.get(classify(act.name), ("Corsa", "k-easy"))
    km = re.match(r"([\d.]+)", f.get("Distance", ""))
    pace = re.match(r"(\d+:\d+)", f.get("Pace", ""))
    hr = re.match(r"(\d+)", f.get("Heart Rate", ""))
    rpe = re.match(r"(\d+)", f.get("RPE", ""))
    stats = [
        stat(f"{float(km.group(1)):.1f}" if km else "—", "km"),
        stat(pace.group(1) if pace else "—", "min/km"),
        stat(hr.group(1) if hr else "—", "FC media"),
        stat(rpe.group(1) if rpe else "—", "RPE"),
    ]
    feeling = re.sub(r"\s*\(\d+/100\)", "", f.get("Sensazione", "")).strip()
    feel = f'<span class="feel {FEELING.get(feeling, "f-mid")}">{html.escape(feeling)}</span>' if feeling else ""
    out = [
        f'<article class="sess {css}">',
        f'<div class="sh"><span class="kind">{label}</span><span class="day">{short_date(act.day)}</span>{feel}</div>',
        f'<h4>{html.escape(act.name)}</h4>',
        f'<div class="stats">{"".join(stats)}</div>',
    ]
    if f.get("Note"):
        out.append(f'<blockquote class="note">{html.escape(f["Note"])}</blockquote>')
    if review:
        verdict = next((ln for ln in review if ln.startswith("**Verdict:**")), review[0])
        rest = [ln for ln in review if ln is not verdict]
        out.append(f'<div class="rev"><span class="who">Coach</span>{inline(re.sub(r"^\*\*Verdict:\*\*\s*", "", verdict))}')
        if rest:
            out.append(f'<details><summary>Review completa</summary><ul>{review_items(rest)}</ul></details>')
        out.append("</div>")
    out.append("</article>")
    return "\n".join(out)


def render_minor(acts: list[Activity]) -> str:
    """One line for warm-ups, strides and other short extras."""
    if not acts:
        return ""
    items = []
    for act in acts:
        km = re.match(r"([\d.]+)", act.fields.get("Distance", ""))
        items.append(f"{short_date(act.day)} {html.escape(act.name)}{f' · {float(km.group(1)):.1f} km' if km else ''}")
    return f'<p class="minor">Extra: {" &nbsp;·&nbsp; ".join(items)}</p>'


def coaching_note_link(week: Week) -> str:
    path = ROOT / "coaching-log" / f"week-{week.number + 1}-coaching-notes.md"
    if not path.exists():
        return ""
    url = REPO_URL + path.relative_to(ROOT).as_posix()
    return f'<a class="more" href="{url}">Note di coaching complete →</a>'


def planned_km(week: Week) -> float | None:
    match = re.search(r"\*\*Volume[^*]*\*\*:\s*~?([\d.]+)", week.plan_md)
    return float(match.group(1)) if match else None


def week_kind(week: Week, phase: str) -> str:
    if any(classify(a.name) == "race" for a in week.activities) or "Gara" in week.title:
        return "race"
    if re.search(r"Scarico|Recupero", phase + week.title):
        return "light"
    return "load"


def render_week(week: Week, phase: str, current: bool) -> str:
    km = run_km(week)
    plan = planned_km(week)
    name, _, dates = week.title.partition("(")
    dates = dates.rstrip(")").strip() or week.log_range
    state = '<span class="state ok">✓ chiusa</span>' if week.done else '<span class="state cur">● in corso</span>' if current else ""
    tag = {"race": "🏁 gara", "light": "scarico", "load": "carico"}[week_kind(week, phase)]
    title = name.strip() or (phase.split("·", 1)[-1].strip() if phase else "")
    pct = min(km / plan, 1.2) / 1.2 * 100 if plan else 0
    bar = (
        f'<div class="vol"><div class="vt"><b>{km:.1f}</b> / {plan:.1f} km</div>'
        f'<div class="vb"><i style="width:{pct:.0f}%"></i><em style="left:{100 / 1.2:.0f}%"></em></div></div>'
        if plan else f'<div class="vol"><div class="vt"><b>{km:.1f}</b> km</div></div>'
    )
    main = [a for a in week.activities if classify(a.name) not in ("warmup", "strides")]
    minor = [a for a in week.activities if classify(a.name) in ("warmup", "strides")]
    parts = [
        f'<section id="s{week.number}" class="wk{" now" if current else ""}">',
        '<div class="wh">',
        f'<div class="wn">S{week.number}</div>',
        f'<div class="wt"><div class="wd">{html.escape(dates)} {state}</div>'
        f'<h2>{html.escape(title)}</h2>'
        f'<div class="wp"><span class="chip">{tag}</span>{html.escape(phase)}</div></div>',
        bar,
        "</div>",
    ]
    if week.week_review:
        parts.append(f'<div class="wr"><span class="who">Il commento del coach</span><ul>{review_items(week.week_review)}</ul></div>')
    if main:
        cards = "\n".join(render_activity(a, week.session_reviews.get(a.day.isoformat())) for a in main)
        parts.append(f'<div class="sessions">{cards}</div>')
    footer = render_minor(minor) + coaching_note_link(week)
    if footer:
        parts.append(f'<div class="wf">{footer}</div>')
    parts.append("</section>")
    return "\n".join(parts)


def render_chart(weeks: list[Week], phases: dict[int, str], current: int | None) -> str:
    """Weekly km as clickable bars, with the planned km as a tick."""
    top = max([run_km(w) for w in weeks] + [planned_km(w) or 0 for w in weeks] + [1])
    cols = []
    for w in weeks:
        km, plan = run_km(w), planned_km(w)
        kind = week_kind(w, phases.get(w.number, ""))
        tick = f'<em style="bottom:{(plan / top) * 100:.0f}%"></em>' if plan else ""
        cols.append(
            f'<a class="col {kind}{" now" if w.number == current else ""}" href="#s{w.number}" '
            f'title="S{w.number}: {km:.1f} km{f" su {plan:.1f} di piano" if plan else ""}">'
            f'<span class="bv">{km:.0f}</span><span class="bw"><i style="height:{(km / top) * 100:.0f}%"></i>{tick}</span>'
            f'<span class="bl">S{w.number}</span></a>'
        )
    legend = (
        '<div class="legend"><span><i style="background:var(--s1)"></i>carico</span>'
        '<span><i style="background:var(--neutral)"></i>scarico / recupero</span>'
        '<span><i style="background:var(--s2)"></i>gara</span>'
        '<span><i class="line" style="border-top:2px solid var(--text-primary)"></i>piano</span></div>'
    )
    return f'<div class="card chartc"><h3>Km per settimana</h3>{legend}<div class="bars">{"".join(cols)}</div></div>'


PAGE_CSS = """
a { color: var(--s1); }
.chartc { margin-top: 18px; }
.bars { display: flex; gap: 6px; align-items: stretch; height: 170px; margin-top: 8px; }
.col { flex: 1; display: flex; flex-direction: column; align-items: center; text-decoration: none; color: var(--text-muted); min-width: 0; }
.bw { flex: 1; width: 100%; position: relative; display: block; }
.bw i { position: absolute; bottom: 0; left: 12%; right: 12%; border-radius: 4px 4px 0 0; background: var(--s1); }
.col.light .bw i { background: var(--neutral); }
.col.race .bw i { background: var(--s2); }
.bw em { position: absolute; left: 4%; right: 4%; height: 0; border-top: 2px solid var(--text-primary); }
.bv { font-size: 11px; font-variant-numeric: tabular-nums; }
.bl { font-size: 11px; margin-top: 4px; }
.col.now .bl { color: var(--s1); font-weight: 650; }
.col:hover .bw i { filter: brightness(1.12); }
.wk { background: var(--surface-1); border: 1px solid var(--border); border-radius: 14px; padding: 18px 18px 14px; margin-top: 22px; scroll-margin-top: 12px; overflow-wrap: anywhere; }
.wk.now { border-color: var(--s1); box-shadow: 0 0 0 3px color-mix(in srgb, var(--s1) 14%, transparent); }
.wh { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; }
.wn { font-size: 30px; font-weight: 750; letter-spacing: -0.02em; color: var(--s1); min-width: 58px; font-variant-numeric: tabular-nums; }
.wt { flex: 1 1 220px; min-width: 0; }
.wt h2 { font-size: 18px; margin: 1px 0 3px; }
.wd { font-size: 12.5px; color: var(--text-muted); }
.wp { font-size: 12.5px; color: var(--text-secondary); }
.chip { display: inline-block; font-size: 11px; padding: 1px 8px; border-radius: 99px; border: 1px solid var(--border); margin-right: 8px; color: var(--text-secondary); }
.state { margin-left: 6px; font-weight: 600; } .ok { color: var(--good-text); } .cur { color: var(--s1); }
.vol { flex: 0 1 190px; min-width: 150px; }
.vt { font-size: 12.5px; color: var(--text-secondary); text-align: right; font-variant-numeric: tabular-nums; }
.vt b { font-size: 18px; color: var(--text-primary); }
.vb { position: relative; height: 7px; border-radius: 99px; background: var(--grid); margin-top: 5px; }
.vb i { position: absolute; inset: 0 auto 0 0; border-radius: 99px; background: var(--s1); }
.vb em { position: absolute; top: -3px; bottom: -3px; width: 2px; background: var(--text-primary); }
.wr { margin-top: 14px; padding: 10px 14px; border-radius: 10px; background: color-mix(in srgb, var(--s1) 8%, var(--surface-1)); border-left: 3px solid var(--s1); font-size: 13.5px; }
.wr ul { margin: 4px 0 0; padding-left: 18px; } .wr li { margin: 3px 0; }
.who { display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); margin-bottom: 2px; }
.sessions { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(270px, 100%), 1fr)); gap: 12px; margin-top: 14px; }
.sess { border: 1px solid var(--border); border-top: 4px solid var(--kc); border-radius: 10px; padding: 10px 12px 12px; background: var(--page); --kc: var(--neutral); }
.k-int { --kc: var(--s1); } .k-tempo { --kc: var(--s2); } .k-long { --kc: var(--s3); } .k-race { --kc: var(--s4); } .k-easy { --kc: var(--neutral); }
.sh { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.kind { font-weight: 650; color: var(--kc); text-transform: uppercase; letter-spacing: 0.04em; font-size: 11px; }
.k-easy .kind { color: var(--text-secondary); }
.day { color: var(--text-muted); }
.feel { margin-left: auto; font-size: 11px; padding: 1px 8px; border-radius: 99px; }
.f-good { color: var(--good-text); background: color-mix(in srgb, var(--good) 14%, transparent); }
.f-mid { color: var(--text-secondary); background: var(--grid); }
.f-low { color: var(--critical); background: color-mix(in srgb, var(--critical) 12%, transparent); }
.sess h4 { margin: 4px 0 8px; font-size: 14px; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; }
.st b { display: block; font-size: 17px; font-variant-numeric: tabular-nums; }
.st span { font-size: 10.5px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.03em; }
.note { margin: 10px 0 0; padding: 0 0 0 10px; border-left: 2px solid var(--border); font-size: 13px; color: var(--text-secondary); font-style: italic; }
.rev { margin-top: 10px; padding: 8px 10px; border-radius: 8px; background: var(--surface-1); border: 1px solid var(--border); font-size: 13px; }
.rev details { margin-top: 4px; } .rev summary { font-size: 12px; }
.rev ul { margin: 4px 0 0; padding-left: 18px; } .rev li { margin: 3px 0; }
.wf { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px 16px; margin-top: 12px; font-size: 12.5px; }
.minor { margin: 0; color: var(--text-muted); }
.more { margin-left: auto; }
nav.weeks { display: flex; flex-wrap: wrap; gap: 6px; margin: 14px 0 0; }
nav.weeks a { font-size: 12.5px; text-decoration: none; color: var(--text-secondary); border: 1px solid var(--border); border-radius: 99px; padding: 2px 9px; background: var(--surface-1); }
nav.weeks a.done { color: var(--good-text); }
nav.weeks a.now { color: var(--s1); border-color: currentColor; }
"""


def build() -> str:
    _, phases, weeks = parse_plan()
    for week in weeks:
        parse_log(week)
    pre = Week(0, "Ripresa prima del piano (24-30 agosto)", "Nessun piano: uscite libere di ripresa prima dell'inizio del 31 agosto.", True)
    parse_log(pre)
    current = next((w.number for w in weeks if not w.done), None)
    template = TEMPLATE.read_text()
    css = template[template.index("<style>") + 7 : template.index("</style>")]
    css = css[: css.index("#tip")] + PAGE_CSS
    done_weeks = sum(w.done for w in weeks)
    sessions = sum(1 for w in weeks for a in w.activities if a.fields.get("RPE"))
    total_km = sum(run_km(w) for w in weeks)
    tiles = [
        ("Settimane", f"{done_weeks} / {len(weeks)}", "chiuse sul totale del piano"),
        ("Km corsi", f"{total_km:.0f}", "S1 → oggi, riscaldamenti inclusi"),
        ("Sedute con RPE", str(sessions), "votate a fine corsa"),
        ("Gare", "Roma 5K · Best Woman 10K", "8 novembre · 6 dicembre"),
    ]
    tiles_html = "".join(f'<div class="tile"><div class="k">{k}</div><div class="v">{v}</div><div class="d">{d}</div></div>' for k, v, d in tiles)
    tiles_html = tiles_html.replace('<div class="v">Roma 5K · Best Woman 10K</div>', '<div class="v" style="font-size:18px">Roma 5K · Best Woman 10K</div>')
    chips = "".join(
        f'<a href="#s{w.number}" class="{"done" if w.done else "now" if w.number == current else ""}">S{w.number}</a>' for w in weeks
    ) + '<a href="#s0">S0</a>'
    ordered = sorted(weeks, key=lambda w: w.number, reverse=True)
    body = "\n".join(render_week(w, phases.get(w.number, ""), w.number == current) for w in ordered)
    body += "\n" + render_week(pre, "", False)
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Periodo 1 · Autunno 2026</title>
<link rel="icon" href="icon.png">
<style>{css}</style>
</head>
<body>
<div class="wrap">
  <header>
    <a href="index.html">← Fidippide</a> · <a href="dashboard.html">Dashboard del piano</a> · <a href="progressi.html">Progressi</a>
    <h1>Periodo 1 · Autunno 2026</h1>
    <p class="sub">14 settimane: 10 verso la Roma 5K, 4 verso la Best Woman 10K. Per ogni settimana le sedute fatte, le note dell'atleta e il commento del coach.</p>
    <nav class="weeks">{chips}</nav>
  </header>
  <div class="tiles">{tiles_html}</div>
  {render_chart(weeks, phases, current)}
{body}
  <p class="foot" style="margin-top:28px">Generato il {date.today().isoformat()} · dati da training-plan.md e training-log/week-*.md · <a href="dashboard.html">← Dashboard del piano</a></p>
</div>
</body>
</html>
"""


def main() -> None:
    OUTPUT.write_text(build())
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
