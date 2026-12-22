#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["garminconnect==0.3.11", "python-dotenv>=1.0", "pyyaml>=6"]
# ///
"""Compute the Capacity Score (CS) for every Tempo run, continuous or as cruise
intervals, and for every race, with at least MIN_BLOCK_MINUTES of threshold work.

Races are scored with the same formula but logged as source "Gara": race
adrenaline (and, so far, wrist HR) make them a separate reference, compared
only with other races, never with the Tempo trend (agreed with the athlete on
2026-12-06).

CS = (speed_m_s / HR) * effective_minutes * 100 * C * M_drift

Only threshold work counts: warm-up, cool-down and recoveries are left out. A
block is a stretch faster than BLOCK_PACE_LIMIT_SEC_KM. The work is either one
continuous block (Tempo run) or a sequence of blocks of at least
MIN_REP_SECONDS separated by recoveries of at most MAX_RECOVERY_SECONDS
(cruise intervals, Daniels: ~1' of jog every 5' of work); the sequence with the
most effective minutes is scored. Short reps with long recoveries (the old
3x700m-style Tempos) are not cruise intervals and get no CS.

- speed / HR: efficiency factor over every block minus its first LAG_SECONDS.
  Every block has its own HR ramp (the first after the warm-up, the others
  after a recovery), so each one is read only once HR has caught up with pace:
  a continuous Tempo and cruise intervals are both measured at steady state,
  and the cruise reps don't look more efficient just because their ramps pull
  the average HR down.
- effective_minutes: the whole block for a continuous Tempo; for cruise
  intervals work * work / (work + recovery), so recoveries dilute the work and
  4x5' with 1' counts less than 20' continuous (an N=1 convention, agreed with
  the athlete on 2026-12-02, not a physiological law).
- C (pace control) = share of the analysed seconds whose 30s-smoothed pace is
  not slower than the Tempo band (threshold pace +12"): in the band or faster
  counts. A Tempo slower than the band is not a Tempo, so it scores close to 0:
  this is what keeps the minutes honest, since speed/HR barely changes when pace
  and HR drop together. Faster than the band is not penalised (agreed with the
  athlete on 2026-12-08): the CS measures how long the threshold is held, and
  nobody holds much more than threshold for 20'+, so the duration itself is the
  filter; a Tempo run too fast is a matter for the session review.
- The band is the one in force on the session's date (pace.threshold_history in
  training-zones.yaml), so a logged CS never changes when the threshold moves.
- M_drift = 1.0 if the pace:HR decoupling is <= 5%, else
  max(0.5, 1 - (dec - 5) / 100). Continuous: first half vs second half of the
  analysed block. Cruise intervals: analysed part of the first rep vs the last.

Each scored session gets a "**CS**:" line in training-log/week-N.md, and the
full breakdown goes to running-metrics-log/capacity-score.md.

Usage:
    uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/calculate_capacity_score.py
"""

import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from calculate_decoupling import extract_series, find_activity, is_race, login, markdown_table  # noqa: E402
from calculate_endurance_score import (  # noqa: E402
    DEFAULT_LOGS_DIR,
    annotate_week_logs,
    decoupling_multiplier,
    pace_str,
    parse_logged_runs,
)

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

DEFAULT_OUTPUT = "running-metrics-log/capacity-score.md"
CS_LINE_PREFIX = "**CS**:"
MIN_BLOCK_MINUTES = 20  # minutes of threshold work (continuous or summed over cruise reps)
MIN_REP_SECONDS = 300  # cruise rep: at least 5' (Daniels: 5-15')
MAX_RECOVERY_SECONDS = 180  # cruise recovery: short jog, HR barely drops (Daniels: ~1' per 5' of work)
BLOCK_PACE_LIMIT_SEC_KM = 400  # 6:40/km: faster than warm-up/cool-down (7:10-7:50), slower than any Tempo pace
MAX_GAP_SECONDS = 20  # brief dips below the limit (a bend, a crossing) don't split the block
LAG_SECONDS = 120
SMOOTHING_SECONDS = 30
TRAINING_ZONES_CONFIG = Path(".pheidippides/training-zones.yaml")
TEMPO_BAND_OFFSETS = (-8, 12)  # Tempo band around threshold pace: a longer block may slow a little, never more


def threshold_pace(config: Path = TRAINING_ZONES_CONFIG) -> int:
    """pace.threshold_sec_per_km from training-zones.yaml (375 = 6:15/km if missing)."""
    match = re.search(r"threshold_sec_per_km:\s*(\d+)", config.read_text()) if config.exists() else None
    return int(match.group(1)) if match else 375


def threshold_history(config: Path = TRAINING_ZONES_CONFIG) -> list[tuple[date, int]]:
    """pace.threshold_history from training-zones.yaml: (from date, threshold sec/km), oldest first."""
    text = config.read_text() if config.exists() else ""
    rows = re.findall(r"-\s*from:\s*(\d{4}-\d{2}-\d{2})\s*\n\s*sec_per_km:\s*(\d+)", text)
    return sorted((date.fromisoformat(d), int(sec)) for d, sec in rows)


def threshold_on(day: date, config: Path = TRAINING_ZONES_CONFIG) -> int:
    """Threshold pace in force on a day: the last history row on or before it, else the current value."""
    in_force = [sec for start, sec in threshold_history(config) if start <= day]
    return in_force[-1] if in_force else threshold_pace(config)


def tempo_band(threshold_sec: int) -> tuple[int, int]:
    """Tempo band (fast, slow) in sec/km around a threshold pace: 6:10-6:30/km at 6:18."""
    return tuple(threshold_sec + off for off in TEMPO_BAND_OFFSETS)

# (upper bound, name, typical continuous threshold block, description). The bounds
# assume roughly 1.6-2 CS per minute at threshold: a more efficient runner moves
# up with fewer minutes.
# Levels speak only of duration at the athlete's own threshold, never of performance against
# other runners (agreed with the athlete on 2026-12-08).
LEVELS = [
    (35, "~20' in soglia", "20-22 min", "Il primo blocco continuo alla propria soglia: regge, ma e al limite della durata."),
    (45, "22-28' in soglia", "22-28 min", "Il blocco si allunga senza perdere passo; la FC resta governabile."),
    (60, "28-35' in soglia", "28-35 min", "Mezz'ora alla propria soglia in controllo."),
    (75, "35-45' in soglia", "35-45 min", "Blocchi lunghi alla propria soglia, con deriva contenuta."),
    (100, "45-60' in soglia", "45-60 min", "Quasi un'ora alla propria soglia: la durata di una gara da un'ora."),
    (float("inf"), "Oltre 60' in soglia", "> 60 min", "Oltre un'ora alla propria soglia con la FC stabile."),
]


def level_rows() -> list[list[str]]:
    rows = []
    lower = 0
    for upper, name, minutes, description in LEVELS:
        bounds = f">= {lower}" if upper == float("inf") else f"{lower}-{upper}"
        rows.append([name, bounds, minutes, description])
        lower = upper
    return rows


def level(score: float) -> str:
    return next(name for limit, name, _minutes, _description in LEVELS if score < limit)


def smooth_speed(series: list[tuple[float, float, float]]) -> list[float]:
    """Centered rolling mean of speed over SMOOTHING_SECONDS (by elapsed time, not sample count)."""
    half = SMOOTHING_SECONDS / 2
    smoothed = []
    lo = hi = 0
    total = 0.0
    for t, _hr, _speed in series:
        while hi < len(series) and series[hi][0] <= t + half:
            total += series[hi][2]
            hi += 1
        while series[lo][0] < t - half:
            total -= series[lo][2]
            lo += 1
        smoothed.append(total / (hi - lo))
    return smoothed


def find_blocks(series: list[tuple[float, float, float]], smoothed: list[float]) -> list[tuple[int, int]]:
    """Indices [start, end] of every stretch faster than BLOCK_PACE_LIMIT_SEC_KM, gaps <= MAX_GAP_SECONDS bridged."""
    limit_speed = 1000 / BLOCK_PACE_LIMIT_SEC_KM
    blocks: list[tuple[int, int]] = []
    start = last_fast = None
    for i, speed in enumerate(smoothed):
        if speed < limit_speed:
            continue
        if start is not None and series[i][0] - series[last_fast][0] > MAX_GAP_SECONDS:
            blocks.append((start, last_fast))
            start = None
        if start is None:
            start = i
        last_fast = i
    if start is not None:
        blocks.append((start, last_fast))
    return blocks


def work_sequences(series: list[tuple[float, float, float]], blocks: list[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    """Candidate threshold work: every single block, and every run of cruise reps joined by short recoveries."""
    def secs(block: tuple[int, int]) -> float:
        return series[block[1]][0] - series[block[0]][0]

    candidates = [[b] for b in blocks]
    reps = [b for b in blocks if secs(b) >= MIN_REP_SECONDS]
    group: list[tuple[int, int]] = []
    for rep in reps:
        if group and series[rep[0]][0] - series[group[-1][1]][0] > MAX_RECOVERY_SECONDS:
            if len(group) > 1:
                candidates.append(group)
            group = []
        group.append(rep)
    if len(group) > 1:
        candidates.append(group)
    return candidates


def effective_minutes(series: list[tuple[float, float, float]], sequence: list[tuple[int, int]]) -> tuple[float, float, float]:
    """(work, recovery, effective) minutes of a sequence of blocks."""
    work = sum(series[e][0] - series[s][0] for s, e in sequence) / 60
    recovery = sum(series[sequence[k + 1][0]][0] - series[sequence[k][1]][0] for k in range(len(sequence) - 1)) / 60
    return work, recovery, work * work / (work + recovery)


def score_block(series: list[tuple[float, float, float]], threshold_sec: int) -> dict | None:
    """CS components for the best threshold work (continuous block or cruise intervals), or None if there is none.

    When the best work is shorter than MIN_BLOCK_MINUTES the result has "cs": None.
    """
    smoothed = smooth_speed(series)
    blocks = find_blocks(series, smoothed)
    if not blocks:
        return None
    sequence = max(work_sequences(series, blocks), key=lambda seq: effective_minutes(series, seq)[2])
    work, recovery, effective = effective_minutes(series, sequence)
    base_info = {"block_minutes": effective, "work_minutes": work, "recovery_minutes": recovery, "reps": len(sequence)}
    if work < MIN_BLOCK_MINUTES:
        return {**base_info, "cs": None}

    steady = [[i for i in range(s, e + 1) if series[i][0] >= series[s][0] + LAG_SECONDS] for s, e in sequence]
    analysed = [i for part in steady for i in part]

    def avg(indices: list[int], col: int) -> float:
        return sum(series[i][col] for i in indices) / len(indices)

    hr, speed = avg(analysed, 1), avg(analysed, 2)
    if len(sequence) == 1:
        mid = series[analysed[0]][0] + (series[analysed[-1]][0] - series[analysed[0]][0]) / 2
        first = [i for i in analysed if series[i][0] <= mid]
        second = [i for i in analysed if series[i][0] > mid]
    else:
        first, second = steady[0], steady[-1]
    ef1 = avg(first, 2) / avg(first, 1)
    ef2 = avg(second, 2) / avg(second, 1)
    decoupling_pct = (ef1 - ef2) / ef1 * 100

    slow_band = 1000 / tempo_band(threshold_sec)[1]
    in_band = sum(1 for i in analysed if smoothed[i] >= slow_band) / len(analysed)

    m_drift = decoupling_multiplier(decoupling_pct)
    base = speed / hr * effective * 100
    return {
        **base_info, "speed": speed, "hr": hr,
        "decoupling_pct": decoupling_pct, "m_drift": m_drift, "c": in_band,
        "base": base, "cs": base * in_band * m_drift, "threshold_sec": threshold_sec,
    }


def band_str(threshold_sec: int) -> str:
    return "-".join(pace_str(1000 / sec).removesuffix("/km") for sec in tempo_band(threshold_sec))


def work_str(r: dict) -> str:
    if r["reps"] == 1:
        return f"continuo {r['work_minutes']:.1f} min"
    return f"{r['reps']} frazioni, {r['work_minutes']:.1f} min (rec. {r['recovery_minutes']:.1f})"


def write_log(path: Path, results: list[dict]) -> None:
    headers = ["Data", "Attivita", "Fonte", "Lavoro", "Minuti efficaci", "Passo blocco", "FC blocco", "Fascia", "C (non piu lento)",
               "Decoupling", "M_drift", "Base", "CS", "Livello"]
    rows = [[
        r["date"].isoformat(),
        r["name"],
        "Gara" if r.get("race") else "Tempo",
        work_str(r),
        f"{r['block_minutes']:.1f} min",
        pace_str(r["speed"]),
        f"{r['hr']:.0f} bpm",
        band_str(r["threshold_sec"]),
        f"{r['c'] * 100:.0f}%",
        f"{r['decoupling_pct']:.1f}%",
        f"{r['m_drift']:.2f}",
        f"{r['base']:.1f}",
        f"{r['cs']:.1f}",
        level(r["cs"]),
    ] for r in results]

    band = band_str(threshold_pace())
    lines = [
        "# Capacity Score Log",
        "",
        "Score di capacita aerobica dei Tempo run, continui o a frazioni (cruise intervals), e delle gare: `CS = (velocita m/s / FC) x minuti efficaci x 100 x C x M_drift`.",
        "",
        "- **Cosa misura**: per quanto tempo l'atleta tiene la propria soglia, non la prestazione. Una gara da un'ora e un'ora in soglia: un CS appena piu basso in una gara piu veloce vuol dire qualche minuto in meno in soglia, non una gara peggiore (la prestazione la dicono tempo ed efficienza).",
        "- **Gare**: stessa formula, fonte \"Gara\". Adrenalina di gara e FC spesso dal polso: un CS di gara si confronta solo con altre gare, non con il trend dei Tempo (deciso con l'atleta il 6/12/2026).",
        f"- **Lavoro**: i tratti sotto {pace_str(1000 / BLOCK_PACE_LIMIT_SEC_KM)}; riscaldamento, recuperi e defaticamento esclusi. Un blocco continuo, oppure frazioni di almeno {MIN_REP_SECONDS // 60} minuti con recuperi di al massimo {MAX_RECOVERY_SECONDS // 60} minuti. Serve almeno {MIN_BLOCK_MINUTES} minuti di lavoro.",
        "- **Minuti efficaci**: continuo, la durata del blocco; a frazioni, lavoro x lavoro / (lavoro + recupero): i recuperi diluiscono il lavoro (convenzione N=1 del 2/12/2026).",
        f"- **Passo e FC**: medie di ogni blocco senza i suoi primi {LAG_SECONDS // 60} minuti, in cui la FC sta ancora salendo (dopo il riscaldamento o dopo il recupero): continuo e frazioni si leggono entrambi a regime.",
        f"- **C (controllo del passo)**: quota del lavoro analizzato corsa non piu lenta della fascia Tempo, cioe soglia +12\" (passo medio su {SMOOTHING_SECONDS}s); in fascia o piu veloce conta tutto (deciso con l'atleta l'8/12/2026). Un Tempo piu lento della fascia non e un Tempo: C crolla e il CS con lui. Piu veloce non si penalizza: oltre la soglia non si regge per 20' e piu, quindi fa da filtro la durata; un Tempo troppo veloce si discute nella review.",
        f"- **Fascia del giorno**: ogni seduta si legge con la soglia in vigore quel giorno (`pace.threshold_history` in `.pheidippides/training-zones.yaml`; oggi {band}/km), cosi un CS scritto non cambia quando la soglia si aggiorna.",
        "- **M_drift (deriva)**: decoupling passo:FC tra prima e seconda meta del blocco continuo, o tra la prima e l'ultima frazione; 1.0 se <= 5%, altrimenti 1 - (decoupling - 5)/100.",
        "- **Da guardare oltre al CS**: la FC del blocco a parita di passo. Se scende nelle settimane, la capacita aerobica sta migliorando.",
        "",
        "## Categorie",
        "",
        *markdown_table(["Livello", "CS", "Minuti a soglia", "Capacita aerobica"], level_rows()),
        "",
        "I livelli parlano solo di durata alla propria soglia, mai di prestazione rispetto ad altri. Le durate indicative valgono per circa 1.6-2 punti di CS al minuto: chi e piu efficiente, cioe piu veloce a parita di FC, sale di livello con meno minuti.",
        "",
        "## Tempo run e gare",
        "",
        *(markdown_table(headers, rows) if rows else [f"Nessun Tempo o gara con almeno {MIN_BLOCK_MINUTES} minuti di lavoro a soglia finora."]),
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))


def parse_args():
    parser = argparse.ArgumentParser(description="Compute the Capacity Score of every Tempo run and race with enough threshold work")
    parser.add_argument("--logs-dir", default=DEFAULT_LOGS_DIR)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if load_dotenv:
        load_dotenv(Path(".pheidippides/.env"))
        load_dotenv()
    email = os.getenv("GARMIN_EMAIL")
    password = os.getenv("GARMIN_PASSWORD")
    if not email or not password:
        print("Set GARMIN_EMAIL and GARMIN_PASSWORD before running this script.", file=sys.stderr)
        return 1

    tempos = []
    for r in parse_logged_runs(args.logs_dir):
        race = is_race(None, r["name"])
        if race or any(k in r["name"].lower() for k in ("tempo", "cruise")):
            tempos.append({**r, "race": race})
    token_dir = os.path.expanduser(os.getenv("GARMINTOKENS") or "~/.garmin-running-coach-tokens")
    client = login(email, password, token_dir)

    scored = []
    for run in tempos:
        activity = find_activity(client, run["date"].isoformat(), run["name"])
        block = score_block(extract_series(client, activity["activityId"]), threshold_on(run["date"]))
        if block is None or block["cs"] is None:
            minutes = 0 if block is None else block["block_minutes"]
            print(f"{run['date']} {run['name']}: lavoro a soglia {minutes:.1f} min efficaci - nessun CS")
            scored.append({**run, "cs": None})
            continue
        r = {**run, **block}
        scored.append(r)
        print(f"{r['date']} {r['name']}: CS {r['cs']:.1f} ({level(r['cs'])}) - {work_str(r)}, {r['block_minutes']:.1f} min efficaci, "
              f"{pace_str(r['speed'])} @ {r['hr']:.0f} bpm, C {r['c']:.2f}, dec {r['decoupling_pct']:.1f}%")

    write_log(Path(args.output), [r for r in scored if r["cs"] is not None])
    annotate_week_logs(args.logs_dir, scored, CS_LINE_PREFIX, "cs", lambda v: f"{v:.1f} ({level(v)})")
    print(f"Logged to {args.output} and {args.logs_dir}/week-*.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
