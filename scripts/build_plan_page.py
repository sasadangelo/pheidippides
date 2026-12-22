#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Build docs/piano-pN.html: each training period's plan week by week, with what was done.

Periods come from the athlete's .pheidippides/config.yml (`periods`, oldest first; the last one is
the current plan, usually training-plan.md; closed ones are archived under history/). Plan weeks are
numbered continuously across periods (e.g. P1 S1-S14, P2 S15-S28).

For every plan week (titles and planned km from training-plan.md) it shows the
activities actually run with the athlete's notes (from training-log/week-N.md),
the coach's session reviews and the concise weekly review (both from the
``## Coach Review`` section of the week file). Plan week SX lives in
training-log/week-(X+1).md (the sync numbering starts one week earlier).

Every activity also gets a detail page in docs/piano-pN/ (all fields, laps, the
planned session, the athlete's note and the full coach review), linked from its
card. The page shows the intensity distribution (easy vs quality, by time and
km): a lap counts as quality when it belongs to a race, or to an intervals or
Tempo session and is faster than threshold pace + 20" (the slow edge of the
Tempo band); warm-up, recoveries
(walked or jogged), cool-down, long and easy runs, shakeouts and strides are easy.

Usage, from the athlete's repository:
    uv run ${CLAUDE_PLUGIN_ROOT}/scripts/build_plan_page.py             # every period
    uv run ${CLAUDE_PLUGIN_ROOT}/scripts/build_plan_page.py --period 2  # one period
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pheidippides_athlete import athlete_root, get, load_config, zones_path  # noqa: E402

ROOT = athlete_root()
CONFIG = load_config()
SITE = ROOT / get(CONFIG, "site.dir", "docs")
LOG_DIR = ROOT / "training-log"
TEMPLATE = Path(__file__).with_name("progress_template.html")
ZONES = zones_path()


@dataclass
class Period:
    """One training period (macrocycle) and its page."""

    number: int
    plan: Path
    threshold_sec: int | None  # frozen threshold for a closed period; None = current one from the zones file
    sub: str
    races: str
    race_dates: str
    pre_week: bool = False  # P1 only: the free runs of August before the plan (S0)


def load_periods() -> dict[int, Period]:
    """The athlete's periods from config.yml (`periods`), by number; without any, one period on training-plan.md."""
    periods = {}
    for entry in get(CONFIG, "periods", None) or [{"number": 1, "plan": "training-plan.md"}]:
        number = int(entry["number"])
        periods[number] = Period(
            number,
            ROOT / entry.get("plan", "training-plan.md"),
            entry.get("threshold_sec_per_km"),  # frozen for a closed period, so its split never changes
            entry.get("subtitle", ""),
            entry.get("races", ""),
            entry.get("race_dates", ""),
            pre_week=bool(entry.get("pre_week", False)),
        )
    return periods


PERIODS = load_periods()

# Set by configure() for the period being built.
PERIOD = PERIODS[min(PERIODS)]
PLAN = PERIOD.plan
OUTPUT = SITE / f"piano-p{PERIOD.number}.html"
DETAIL_DIR = SITE / f"piano-p{PERIOD.number}"
from build_progress import classify as classify_progress  # noqa: E402


def classify(name: str) -> str:
    """Session type as in progressi.html, but a shakeout is a planned session of its own."""
    return "shakeout" if "shakeout" in name.lower() else classify_progress(name)

# Links from the pages to files of the athlete's repository (coaching notes, plans).
REPO_URL = get(CONFIG, "site.repo_url", "")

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
WEEKDAYS = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MONTHS = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]


@dataclass
class Activity:
    """One activity of a training-log week file."""

    day: date
    name: str
    fields: dict[str, str]
    laps: list[dict[str, str]] = field(default_factory=list)
    week: int = 0

    @property
    def slug(self) -> str:
        return f"{self.day.isoformat()}-{re.sub(r'[^a-z0-9]+', '-', self.name.lower()).strip('-')}"

    @property
    def href(self) -> str:
        return f"piano-p{PERIOD.number}/{self.slug}.html"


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
            while target.startswith("../"):  # the archived plan links back to the repository root
                target = target[3:]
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
        week.activities.append(
            Activity(date.fromisoformat(match.group(1)), match.group(2).strip(), fields, parse_laps(block), week.number)
        )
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


def parse_laps(block: str) -> list[dict[str, str]]:
    """The lap table of an activity, as a list of {column: cell}."""
    table = re.search(r"#### Lap Details\s*\n((?:\|.*\n?)+)", block)
    if not table:
        return []
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in table.group(1).strip().splitlines()]
    header, body = rows[0], [r for r in rows[2:] if len(r) == len(rows[0])]
    return [dict(zip(header, r)) for r in body]


def seconds(text: str) -> int:
    """'0:07:03' or '7:03' -> seconds."""
    parts = [int(p) for p in re.findall(r"\d+", text)]
    total = 0
    for part in parts:
        total = total * 60 + part
    return total


def clock(secs: float) -> str:
    secs = round(secs)
    h, rem = divmod(secs, 3600)
    return f"{h}:{rem // 60:02d}:{rem % 60:02d}" if h else f"{rem // 60}:{rem % 60:02d}"


def threshold_pace() -> int:
    """The period's threshold (sec/km): frozen for a closed period, else from the zones file."""
    if PERIOD.threshold_sec:
        return PERIOD.threshold_sec
    match = re.search(r"threshold_sec_per_km:\s*(\d+)", ZONES.read_text()) if ZONES.exists() else None
    return int(match.group(1)) if match else 375


def configure(number: int) -> None:
    """Point the module at one period's plan, threshold and output files."""
    global PERIOD, PLAN, OUTPUT, DETAIL_DIR, QUALITY_PACE
    PERIOD = PERIODS[number]
    PLAN = PERIOD.plan
    OUTPUT = SITE / f"piano-p{number}.html"
    DETAIL_DIR = SITE / f"piano-p{number}"
    QUALITY_PACE = threshold_pace() + 20


QUALITY_PACE = 375 + 20  # set by configure(); 375 = 6:15/km only until then  # slow edge of the Tempo band: faster laps in intervals/Tempo are quality


def lap_quality(kind: str, lap: dict[str, str]) -> bool:
    """Whether a lap is quality work (see the module docstring for the rule)."""
    if kind == "race":
        return True
    if kind not in ("intervals", "tempo"):
        return False
    km = float(re.match(r"[\d.]+", lap.get("Distance", "0")).group(0))
    secs = seconds(lap.get("Time", "0"))
    return km >= 0.05 and secs / km <= QUALITY_PACE


@dataclass
class Split:
    """Easy and quality time (s) and distance (km)."""

    easy_s: float = 0.0
    qual_s: float = 0.0
    easy_km: float = 0.0
    qual_km: float = 0.0

    def __add__(self, other: "Split") -> "Split":
        return Split(self.easy_s + other.easy_s, self.qual_s + other.qual_s, self.easy_km + other.easy_km, self.qual_km + other.qual_km)

    @property
    def total_s(self) -> float:
        return self.easy_s + self.qual_s

    def pct(self, by_km: bool = False) -> int | None:
        """Easy share in percent (by time unless by_km)."""
        easy, qual = (self.easy_km, self.qual_km) if by_km else (self.easy_s, self.qual_s)
        return round(easy / (easy + qual) * 100) if easy + qual else None

    def ratio(self, by_km: bool = False) -> str:
        pct = self.pct(by_km)
        return "—" if pct is None else f"{pct}/{100 - pct}"


def activity_split(act: Activity) -> Split:
    if act.fields.get("Type", "Run") != "Run":
        return Split()
    kind = classify(act.name)
    if act.laps:
        out = Split()
        for lap in act.laps:
            km = float(re.match(r"[\d.]+", lap.get("Distance", "0")).group(0))
            secs = seconds(lap.get("Time", "0"))
            out += Split(0, secs, 0, km) if lap_quality(kind, lap) else Split(secs, 0, km, 0)
        return out
    km_match = re.match(r"([\d.]+)", act.fields.get("Distance", ""))
    km = float(km_match.group(1)) if km_match else 0.0
    secs = seconds(act.fields.get("Duration", "0"))
    return Split(0, secs, 0, km) if kind == "race" else Split(secs, 0, km, 0)


def week_split(week: Week) -> Split:
    out = Split()
    for act in week.activities:
        out += activity_split(act)
    return out


def split_bar(split: Split, label: bool = True) -> str:
    """A horizontal easy/quality bar with an 80% reference mark."""
    pct = split.pct()
    if pct is None:
        return ""
    text = (
        f'<div class="it"><span><b>{pct}</b>% lento · <b>{100 - pct}</b>% qualità</span>'
        f'<span class="muted">{clock(split.easy_s)} / {clock(split.qual_s)}</span></div>'
        if label else ""
    )
    return f'{text}<div class="ib"><i style="width:{pct}%"></i><em></em></div>'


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
        f'<h4><a href="{act.href}">{html.escape(act.name)} →</a></h4>',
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
        items.append(f'<a href="{act.href}">{short_date(act.day)} {html.escape(act.name)}</a>{f" · {float(km.group(1)):.1f} km" if km else ""}')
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
    if re.search(r"Scarico|Recupero|Transizione|Taper", phase + week.title):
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
    split = week_split(week)
    if split.total_s:
        parts.append(
            f'<div class="wi"><span class="who">Lento vs qualità <span class="muted">(tempo · km {split.ratio(True)})</span></span>'
            f"{split_bar(split)}</div>"
        )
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
.muted { color: var(--text-muted); font-weight: 400; }
.sess h4 a { color: inherit; text-decoration: none; }
.sess h4 a:hover { color: var(--s1); }
.minor a { color: inherit; }
.wi { margin-top: 12px; font-size: 13px; max-width: 520px; }
.it { display: flex; justify-content: space-between; gap: 10px; font-variant-numeric: tabular-nums; }
.ib { position: relative; height: 9px; border-radius: 99px; background: var(--s2); margin-top: 4px; overflow: visible; flex: 1; }
.ib i { position: absolute; inset: 0 auto 0 0; border-radius: 99px 0 0 99px; background: var(--s3); }
.ib em { position: absolute; left: 80%; top: -3px; bottom: -3px; border-left: 2px dashed var(--text-primary); }
"""


def build() -> str:
    _, phases, weeks = parse_plan()
    for week in weeks:
        parse_log(week)
    pre = Week(0, "Ripresa prima del piano (24-30 agosto)", "Nessun piano: uscite libere di ripresa prima dell'inizio del 31 agosto.", True)
    if PERIOD.pre_week:
        parse_log(pre)
    first = min((w.number for w in weeks), default=1)
    current = next((w.number for w in weeks if not w.done), None)
    template = TEMPLATE.read_text()
    css = template[template.index("<style>") + 7 : template.index("</style>")]
    css = css[: css.index("#tip")] + PAGE_CSS
    done_weeks = sum(w.done for w in weeks)
    sessions = sum(1 for w in weeks for a in w.activities if a.fields.get("RPE"))
    total_km = sum(run_km(w) for w in weeks)
    plan_split = sum((week_split(w) for w in weeks), Split())
    tiles = [
        ("Settimane", f"{done_weeks} / {len(weeks)}", "chiuse sul totale del piano"),
        ("Km corsi", f"{total_km:.0f}", f"S{first} → oggi, riscaldamenti inclusi"),
        ("Sedute con RPE", str(sessions), "votate a fine corsa"),
        ("Lento / qualità", plan_split.ratio() if plan_split.total_s else "—", f"per tempo, S{first} → oggi · per km {plan_split.ratio(True)}" if plan_split.total_s else "nessuna seduta ancora"),
        ("Gare", PERIOD.races, PERIOD.race_dates),
    ]
    tiles_html = "".join(f'<div class="tile"><div class="k">{k}</div><div class="v">{v}</div><div class="d">{d}</div></div>' for k, v, d in tiles)
    tiles_html = tiles_html.replace(f'<div class="v">{PERIOD.races}</div>', f'<div class="v" style="font-size:18px">{PERIOD.races}</div>')
    chips = "".join(
        f'<a href="#s{w.number}" class="{"done" if w.done else "now" if w.number == current else ""}">S{w.number}</a>' for w in weeks
    ) + ('<a href="#s0">S0</a>' if PERIOD.pre_week else "")
    # Weeks up to the current one, newest first; then the weeks still to come, in order.
    upto = [w for w in weeks if current is None or w.number <= current]
    ordered = sorted(upto, key=lambda w: w.number, reverse=True) + sorted(
        (w for w in weeks if current is not None and w.number > current), key=lambda w: w.number)
    body = "\n".join(render_week(w, phases.get(w.number, ""), w.number == current) for w in ordered)
    if PERIOD.pre_week:
        body += "\n" + render_week(pre, "", False)
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Training Plan (Period {PERIOD.number})</title>
<link rel="icon" href="icon.png">
<style>{css}</style>
</head>
<body>
<div class="wrap">
  <header>
    <a href="index.html">← Pheidippides</a> · <a href="dashboard-p{PERIOD.number}.html">Dashboard dei risultati</a> · <a href="progressi.html">Progressi</a>
    <h1>Training Plan (Period {PERIOD.number})</h1>
    <p class="sub">{PERIOD.sub} Per ogni settimana le sedute fatte, le note dell'atleta e il commento del coach.</p>
    <nav class="weeks">{chips}</nav>
  </header>
  <div class="tiles">{tiles_html}</div>
  {render_chart(weeks, phases, current)}
{body}
  <p class="foot" style="margin-top:28px">Generato il {date.today().isoformat()} · dati da {PLAN.relative_to(ROOT)} e training-log/week-*.md · <a href="dashboard-p{PERIOD.number}.html">← Dashboard dei risultati</a></p>
</div>
</body>
</html>
"""


PLAN_LABELS = {
    "intervals": ("Ripetute", "Ripetute leggere"),
    "tempo": ("Tempo",),
    "long": ("Lungo",),
    "easy": ("Corsa facile",),
    "shakeout": ("Shakeout",),
}
DETAIL_FIELDS = [
    "Distance", "Duration", "Run time", "Walk time", "Pace", "NGP medio", "Heart Rate", "Power",
    "IF", "TSS", "RPE", "sRPE", "Sensazione", "Decoupling", "ES", "Economia", "Elevation", "Calories", "Meteo",
]
FIELD_LABELS = {
    "Distance": "Distanza", "Duration": "Durata", "Run time": "Tempo di corsa", "Walk time": "Tempo di cammino",
    "Pace": "Passo medio", "Heart Rate": "FC", "Power": "Potenza", "Elevation": "Dislivello", "Calories": "Calorie",
}
DETAIL_CSS = """
.grid2 { margin-top: 14px; }
.card + .card, .grid2 + .card, .card + .grid2 { margin-top: 14px; }
.card ul { margin: 6px 0 4px; padding-left: 18px; } .card li { margin: 3px 0; }
.note { font-size: 14px; }
.kv { width: 100%; border-collapse: collapse; font-size: 13px; }
.kv th { text-align: left; font-weight: 500; color: var(--text-secondary); padding: 5px 12px 5px 0; white-space: nowrap; vertical-align: top; }
.kv td { padding: 5px 0; border-bottom: 1px solid var(--grid); }
.laps td.q { color: var(--s2); font-weight: 600; } .laps td.e { color: var(--s3); }
.laps tr.q td { background: color-mix(in srgb, var(--s2) 7%, transparent); }
.pn { display: flex; justify-content: space-between; gap: 12px; margin-top: 22px; font-size: 13px; }
.pn a { color: var(--s1); }
"""


def plan_line(act: Activity, week: Week) -> str:
    """The planned session of this activity, from the week's plan text."""
    for label in PLAN_LABELS.get(classify(act.name), ()):
        match = re.search(rf"^- \*\*(?:[^*—]*— )?{re.escape(label)}\b.*$", week.plan_md, re.M)
        if match:
            return inline(match.group(0)[2:])
    if classify(act.name) == "race":
        match = re.search(r"^- \*\*[^*]*GARA.*$", week.plan_md, re.M)
        if match:
            return inline(match.group(0)[2:])
    return ""


def render_detail(act: Activity, week: Week, phase: str, prev: Activity | None, nxt: Activity | None, css: str) -> str:
    f = act.fields
    kind = classify(act.name)
    label, _ = SESSION_KINDS.get(kind, ("Corsa", "k-easy"))
    if kind == "warmup":
        label = "Riscaldamento"
    elif kind == "strides":
        label = "Allunghi"
    split = activity_split(act)
    km = re.match(r"([\d.]+)", f.get("Distance", ""))
    pace = re.match(r"(\d+:\d+)", f.get("Pace", ""))
    hr = re.match(r"(\d+)", f.get("Heart Rate", ""))
    tiles = [
        ("Distanza", f"{float(km.group(1)):.2f}" if km else "—", "km"),
        ("Durata", f.get("Duration", "—"), f"corsa {f.get('Run time', '—')}"),
        ("Passo medio", pace.group(1) if pace else "—", f"NGP {f.get('NGP medio', '—')}"),
        ("FC media", hr.group(1) if hr else "—", f.get("Heart Rate", "").partition("(")[2].rstrip(")") or "bpm"),
        ("RPE", f.get("RPE", "—").replace("/10", ""), re.sub(r"\s*\(\d+/100\)", "", f.get("Sensazione", "")) or "non votata"),
        ("Lento / qualità", split.ratio() if split.total_s else "—", f"per km {split.ratio(True)}" if split.total_s else ""),
    ]
    tiles_html = "".join(f'<div class="tile"><div class="k">{k}</div><div class="v">{html.escape(v)}</div><div class="d">{html.escape(d)}</div></div>' for k, v, d in tiles)
    blocks = []
    plan = plan_line(act, week) if week.number else ""
    if plan:
        blocks.append(f'<div class="card"><h3>Il piano</h3><p>{plan}</p></div>')
    if f.get("Note"):
        blocks.append(f'<div class="card"><h3>Le note dell\'atleta</h3><blockquote class="note">{html.escape(f["Note"])}</blockquote></div>')
    review = week.session_reviews.get(act.day.isoformat())
    if review and kind not in ("warmup", "strides"):
        blocks.append(f'<div class="card"><h3>Il commento del coach</h3><ul>{review_items(review)}</ul></div>')
    if split.total_s:
        blocks.append(
            '<div class="card"><h3>Lento vs qualità</h3>'
            f'<p class="hint">Qualità: in ripetute e Tempo i giri più veloci di {clock(QUALITY_PACE)}/km (soglia + 20", il limite lento della fascia Tempo), in gara tutto. '
            "Lento: riscaldamento, recuperi (camminati o corricchiati), defaticamento, lunghi, facili.</p>"
            f'{split_bar(split)}<p class="hint" style="margin-top:6px">Per km: {split.easy_km:.2f} lenti · {split.qual_km:.2f} di qualità ({split.ratio(True)})</p></div>'
        )
    if act.laps:
        cols = list(act.laps[0].keys())
        head = "".join(f'<th{" class=\"l\"" if c == "Lap" else ""}>{html.escape(c)}</th>' for c in cols) + '<th class="l">Parte</th>'
        rows = []
        for lap in act.laps:
            q = lap_quality(kind, lap)
            cells = "".join(f'<td{" class=\"l\"" if c == "Lap" else ""}>{html.escape(lap[c])}</td>' for c in cols)
            rows.append(f'<tr class="{"q" if q else ""}">{cells}<td class="l {"q" if q else "e"}">{"qualità" if q else "lento"}</td></tr>')
        blocks.append(f'<div class="card"><h3>Giri</h3><div class="tw"><table class="laps"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div></div>')
    kv = "".join(
        f"<tr><th>{FIELD_LABELS.get(k, k)}</th><td>{inline(f[k])}</td></tr>" for k in DETAIL_FIELDS if f.get(k)
    )
    blocks.append(f'<div class="card"><h3>Tutti i dati</h3><div class="tw"><table class="kv">{kv}</table></div></div>')
    nav = '<div class="pn">'
    nav += f'<a href="{prev.slug}.html">← {short_date(prev.day)} · {html.escape(prev.name)}</a>' if prev else "<span></span>"
    nav += f'<a href="{nxt.slug}.html">{short_date(nxt.day)} · {html.escape(nxt.name)} →</a>' if nxt else "<span></span>"
    nav += "</div>"
    when = f"{WEEKDAYS[act.day.weekday()]} {short_date(act.day)} {act.day.year}"
    week_label = f"S{week.number}" + (f" · {phase}" if phase else "")
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(act.name)} · {short_date(act.day)}</title>
<link rel="icon" href="../icon.png">
<style>{css}{DETAIL_CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <a href="../piano-p{PERIOD.number}.html#s{week.number}">← Training Plan (Period {PERIOD.number}), settimana S{week.number}</a> · <a href="../dashboard-p{PERIOD.number}.html">Dashboard dei risultati</a> · <a href="../progressi.html">Progressi</a>
    <h1>{html.escape(act.name)}</h1>
    <p class="sub"><span class="chip">{label}</span>{when} · {html.escape(week_label)}</p>
  </header>
  <div class="tiles">{tiles_html}</div>
  {"".join(blocks)}
  {nav}
  <p class="foot" style="margin-top:28px">Generato il {date.today().isoformat()} · dati da training-log/week-{week.number + 1}.md e {PLAN.relative_to(ROOT)}</p>
</div>
</body>
</html>
"""


def build_details() -> int:
    """Write one page per activity in docs/piano-pN/; return how many."""
    _, phases, weeks = parse_plan()
    pre = Week(0, "", "", True)
    if PERIOD.pre_week:
        weeks = [pre, *weeks]
    for week in weeks:
        parse_log(week)
    template = TEMPLATE.read_text()
    css = template[template.index("<style>") + 7 : template.index("</style>")]
    css = css[: css.index("#tip")] + PAGE_CSS
    pairs = [(a, w) for w in sorted(weeks, key=lambda w: w.number) for a in w.activities]
    DETAIL_DIR.mkdir(parents=True, exist_ok=True)
    for old in DETAIL_DIR.glob("*.html"):
        old.unlink()
    for i, (act, week) in enumerate(pairs):
        prev = pairs[i - 1][0] if i else None
        nxt = pairs[i + 1][0] if i + 1 < len(pairs) else None
        page = render_detail(act, week, phases.get(week.number, ""), prev, nxt, css)
        (DETAIL_DIR / f"{act.slug}.html").write_text(page)
    return len(pairs)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--period", type=int, choices=sorted(PERIODS), help="build one period (default: all)")
    args = parser.parse_args()
    for number in [args.period] if args.period else sorted(PERIODS):
        configure(number)
        build_period()


def build_period() -> None:
    print(f"Period {PERIOD.number}:")
    OUTPUT.write_text(build())
    print(f"Wrote {OUTPUT}")
    print(f"Wrote {build_details()} session pages in {DETAIL_DIR}")
    _, _, weeks = parse_plan()
    total = Split()
    for week in weeks:
        parse_log(week)
        split = week_split(week)
        total += split
        if split.total_s:
            print(f"  S{week.number}: easy/quality {split.ratio()} by time, {split.ratio(True)} by km")
    first = min((w.number for w in weeks), default=1)
    print(f"  S{first} -> today: {total.ratio()} by time ({clock(total.easy_s)} / {clock(total.qual_s)}), {total.ratio(True)} by km")


if __name__ == "__main__":
    main()
