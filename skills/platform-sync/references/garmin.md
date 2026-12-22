# Garmin Connect

Reference for the `pheidippides:platform-sync` subagent: how to sync activities and health from Garmin
Connect and push planned workouts to the Garmin calendar. The subagent can't talk to the
athlete: whatever needs the athlete (setup, credentials, MFA, a first start date, a dry-run to
confirm) goes back to the coach as an open point.

## Overview

This connector downloads training data from Garmin Connect and creates weekly markdown summaries in the `training-log` folder. It uses the `garminconnect` Python library directly (via `scripts/garmin_sync.py`) rather than an MCP server.

Each activity gets its own section with distance, duration, pace, a run/walk time split, heart rate, running power (average, normalized, % of threshold, power zone and W/kg, from `power` in `.pheidippides/training-zones.yaml`), the athlete's own RPE rating, any Garmin note, and (when the activity has more than one lap) a lap-by-lap table with a per-lap Power column - useful for checking pace consistency across interval/tempo reps. The sync also maintains `health-log/daily-health.md` with daily resting heart rate, overnight HRV, and sleep summaries.

There are two ways to run it:
- **Auto-sync (default)**: the task is "sync" with no week number. Syncs every missing/stale week since the last sync automatically - see "Auto-Sync Workflow" below.
- **Single week**: the task names a specific week or date range - see "Single-Week Workflow" below.

**Note**: This is a Garmin-specific data import tool. The running coach system also supports:
- Manual training logs - athlete creates markdown files directly
- Conversational input - athlete describes training verbally

## One-Time Setup

Before the first sync, make sure the athlete has:

1. **[uv](https://docs.astral.sh/uv/) installed**: the scripts declare their Python dependencies inline (PEP 723) and `uv run` installs them by itself on the first run.

2. **Provided Garmin credentials**, either as environment variables or in `.pheidippides/.env` in the athlete's repository (copy `${CLAUDE_PLUGIN_ROOT}/templates/env.example`; `.pheidippides/.env` is git-ignored):
   ```
   GARMIN_EMAIL=their-email@example.com
   GARMIN_PASSWORD=their-password
   ```

If either step hasn't been done, stop and report it to the coach, who walks the athlete through it. The athlete never pastes the password into the chat: they set it in the `.env` file or an exported environment variable themselves.

## Auto-Sync Workflow

Use this when the task gives no specific week (e.g. "sync", "sync the missing weeks").

### 1. Confirm setup

Same one-time setup as above (uv + credentials) - if either is missing, stop and report it.

### 2. Run the auto-sync script

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/garmin_sync_weeks.py
```

`training-log/week-N.md` numbering is a **continuous log of real calendar weeks** - it is independent of the training plan's own "Settimana N" phase numbering, since the athlete may have started logging before the formal plan began. This script:
1. Looks at the highest-numbered `training-log/week-N.md` and reads its own `# Training Log: START to END` header to find where the log currently ends.
2. Continues forward in fixed 7-day blocks (Monday-Sunday by default - see `--week-start`) from there, one new week number per block, up to and including the block containing today.
3. Re-syncs the last existing week too if today still falls within it, so newly logged activities get picked up.
4. Writes/overwrites `training-log/week-N.md` for every week it (re)syncs via `garmin_sync.py`.
5. Syncs daily health and sleep data from the first existing training-log date through today via `garmin_sync_health.py`.
5b. Computes the Endurance Score of every long run (Sunday runs, strides excluded) via `calculate_endurance_score.py`: adds `**Decoupling**:` and `**ES**:` lines to each long run in `training-log/week-N.md`, records the decoupling in `running-metrics-log/aerobic-decoupling.md`, and rewrites `running-metrics-log/endurance-score.md` with the full breakdown. It runs over the whole log, not per week, because the score's recency factor needs earlier long runs.
5c. Computes the Capacity Score of every Tempo run with at least 20 minutes of threshold work, continuous or as cruise intervals (reps of 5'+ with recoveries up to 3'), via `calculate_capacity_score.py`: adds a `**CS**:` line to those sessions in `training-log/week-N.md` and rewrites `running-metrics-log/capacity-score.md`. Interval-style Tempo sessions (reps with recoveries) never reach 20 continuous minutes and get no CS.
5d. Estimates VO2max from the steady-state HR/pace relationship of every logged run via `calculate_vo2max.py` (ACSM running equation + Swain %HRR, grade-adjusted speed, HR max from `.pheidippides/training-zones.yaml`, resting HR of the run's own week from `health-log/daily-health.md` so past runs don't shift) and rewrites `running-metrics-log/vo2max.md`, with Garmin's own VO2max per run for comparison. Single runs are noisy (~0.4 points per bpm), so the logged VO2max is not the single-run value: each run updates a time-decayed mean weighted by steady minutes (time constant 21 days), as Garmin does. The current estimate is the value after the last run, with the 28-day median of single runs as a cross-check.
5e. Tracks the threshold pace (pace at `heart_rate.threshold` in `.pheidippides/training-zones.yaml`) via `calculate_threshold.py`: from the steady work segments of Tempo sessions near threshold HR (labelled continuous or repetition-based) and, for races (Garmin event type race, or "gara"/"race" in the name), Friel threshold HR (average from minute 10) and threshold pace = the race's Garmin average pace (GPS distance / watch time); Daniels VDOT is logged for information only and official times are never used. Writes `running-metrics-log/threshold.md`; it never changes plan paces or zones by itself.
5f. Tracks running economy on long runs at a fixed reference pace (7:00-7:20/km, after the first 10 minutes) via `calculate_economy.py`: Efficiency Factor (metres per heartbeat), mechanics index M (vertical ratio and ground contact time against Garmin's green band) and RES = EF x 100 x M, plus RE = speed / (power / weight), the HR-independent power-based effectiveness (Garmin wrist power: read its trend only). Adds an `**Economia**:` line to each long run in `training-log/week-N.md` and rewrites `running-metrics-log/running-economy.md`.
5g. Rebuilds the month-by-month runner profile via `monthly_profile.py` from the metric logs above (no Garmin calls), plus the strength (FS) and mobility/control (MCS) indices of the monthly test in `strength-log/strength-mobility.md` (written by `uv run ${CLAUDE_PLUGIN_ROOT}/skills/strength-coach/scripts/calculate_strength_mobility.py`, to run after each monthly test is logged): `running-metrics-log/monthly-profile.md` (value and index, 100 = first month, per metric) and `running-metrics-log/monthly-profile.svg` (radar of the last three months, the current one dashed, embedded in the dashboard).
6. Makes sure `training-plan.md` documents the week-start convention (adds a note near the top if one isn't already there).

After the health sync (step 5), update `heart_rate.resting_average` in `.pheidippides/training-zones.yaml` to the mean resting HR over the trailing 7 calendar days (the same window as the "7d acceptable range" column in `health-log/daily-health.md` - its midpoint is that mean), then run `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/calculate_hr_zones.py` to recalculate the zones and refresh `running-metrics-log/heart-rate-zones.md` and the current week's training log. Do this every auto-sync, not just when the athlete asks - it's what keeps the zones matched to current fitness. Skip it only if resting HR data is unavailable for the period.

The Garmin sync does **not** update the athlete's maximum heart rate, though. It updates resting heart rate, HRV, and sleep, but FC max must be explicitly provided or confirmed by the athlete before `.pheidippides/training-zones.yaml` is changed. Do not infer FC max from a single activity or from an estimated maximum.

**If it errors that training-log is empty and no `--start-date` was given**: this is the very first sync - there's no way to know when the athlete's log should begin. Use the start date in the task (onboarding gives the Monday 4 weeks ago); if there is none, report it as an open point. Then run:
```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/garmin_sync_weeks.py --start-date YYYY-MM-DD
```
(add `--week-start sunday` if their weeks run Sunday-Saturday instead of Monday-Sunday). After that first run, later syncs need no extra arguments - they continue from the last synced week automatically.

### 3. Report the Result

Report which week(s) were synced (with date ranges) and, for each, the activity count from the script output. If nothing was pending, say training-log is already up to date. If a week failed (e.g. login/MFA issue), surface the error and stop rather than silently skipping.

## Single-Week Workflow

Use this when the task names a specific week to sync.

### 1. Get the Week Number

Take the week number from the task (`--week`); the file is saved as `training-log/week-{n}.md`.

### 2. Determine the Date Range

By default the script looks back 7 days from today. For a specific week, use the start/end dates in the task (`--start-date` / `--end-date`, format `YYYY-MM-DD`).

### 3. Run the Sync Script

Run it via Bash from the project root:

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/garmin_sync.py --week <n> [--days 7] [--start-date YYYY-MM-DD --end-date YYYY-MM-DD] [--unit mi|km] [--min-distance-km 0.8]
```

The script will:
1. Log in to Garmin Connect (reusing a cached session token after the first login, so no repeated MFA)
2. Fetch all "Run"-type activities in the date range via `get_activities_by_date`
3. Drop stray sub-threshold activities (default under 0.8km - accidental watch start/stop blips, not real sessions); it prints which ones it ignored
4. For each remaining activity, fetch lap splits via `get_activity_splits` (shown only when there's more than one lap) and compute a run/walk time split from second-by-second speed samples via `get_activity_details`
5. Fetch the athlete's post-run self-evaluation via `get_activity` (`summaryDTO.directWorkoutRpe`, 10-100 scale, and `directWorkoutFeel`, 0-100): written as `**RPE**` (1-10), `**sRPE**` (Foster session load = RPE x minutes) and `**Sensazione**` when the athlete rated the run
5b. Fetch the weather at the start of each run via `get_activity_weather` (nearest station, often an airport; imperial units converted to Celsius): written as `**Meteo**` with temperature, apparent temperature, dew point, humidity, sky and the summer heat band (`caldo` / `molto caldo`, thresholds in `season-plan.md`). It is shade air temperature at the station (an airport is often ventilated), so running in the sun feels 3-5°C hotter; dew point is the reliable value
6. Write `training-log/week-{n}.md` with one section per activity, including Garmin's calorie estimate when available, plus weekly totals (average RPE and total sRPE over rated activities)

Daily recovery and sleep data can be synced directly with:
```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/garmin_sync_health.py --start-date YYYY-MM-DD [--end-date YYYY-MM-DD]
```
It writes `health-log/daily-health.md`. The displayed acceptable ranges are rolling 7-day average +/- 1 rolling standard deviation, requiring at least three observations. They are descriptive wearable-data baselines, not medical thresholds.

After this, also update `heart_rate.resting_average` in `.pheidippides/training-zones.yaml` to the current 7-day resting HR mean and run `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/calculate_hr_zones.py` (see the note in the Auto-Sync Workflow above) so the zones stay current. FC max still requires explicit athlete confirmation before changing it.

**If the script errors on login**: Garmin occasionally requires an MFA code on first login from a new machine; the `garminconnect` library prompts for it interactively in the terminal, so the athlete must run that first login themselves (report it to the coach with the command). Subsequent runs reuse the cached token in `GARMINTOKENS` (default `~/.garmin-running-coach-tokens`) and won't prompt again. If you see a 401 immediately after "Logging in...", the cached token directory is usually stale or was written by a different tool/library version - delete it (or point `GARMINTOKENS` at a fresh directory) and retry. Don't point `GARMINTOKENS` at a directory shared with another Garmin integration - incompatible cached tokens there cause exactly this kind of confusing failure.

**If dependencies are missing**: run the script with `uv run`, which installs them (or `pip install garminconnect python-dotenv pyyaml`).

### 4. Read the Result

Read `training-log/week-{n}.md` to confirm the sync worked.

### 5. Provide Summary

After syncing, report:
- Week number and date range covered
- Number of activities synced (and how many stray blips were ignored, if any)
- File location (`training-log/week-{n}.md`)
- Any activities that got lap-by-lap detail

## Push Workouts Workflow

Use this when the task is to put planned sessions on the watch (the coach sends the sessions or the week to push). It goes the other way from the sync: the plan becomes structured workouts in the Garmin Connect calendar, and the watch downloads them on its next sync.

### 1. Translate the current week of `training-plan.md`

Take the sessions from today to the end of the current plan week (the next week too, if the athlete asks) and write a SPEC JSON file in the scratchpad (format in the docstring of `scripts/garmin_workouts.py`). Rules:
- **Intervals and Tempo**: warmup, the reps or the continuous block with the plan's **pace range** (`"pace": ["fast", "slow"]`), recoveries by time or distance as written, cooldown. Where the plan names a slower half of the range as a condition (e.g. resting HR >60), keep the full range and put the condition in `description`.
- **Easy, long run and shakeout**: **distance only**, no pace target - the athlete regulates by feel. Split into warmup/main/cooldown only when the plan does.
- **Races**: not pushed unless the athlete asks.
- **Strength** (only when the athlete asks): a separate workout with `"sport": "strength"` on the same day as the run. Exercises from Garmin's catalog as `"exercise": "CATEGORY/NAME"` (check names in https://connect.garmin.com/web-data/exercises/Exercises.json), reps or time per side as separate steps, rest steps between sets, stretching in `description`. Choose exercises that fit the setting in the athlete's profile (e.g. a park in running shoes: no towel, no mirror). In recovery/race weeks push the half block the plan prescribes.
- **Mobility**: not pushed unless the athlete asks (the pre-run routine is usually done without the watch). When asked: a single undated workout (no `date` in the SPEC: library only, never scheduled; re-pushing replaces it by name).
- Rest days: nothing to push.
- Name: `S<n> <session>` in English (e.g. `S10 Light intervals`), short enough for the watch screen; plan notes that matter during the run go in `description`. Names must be unique within the week (the watch copies only one of two same-named workouts): when two sessions share a type, add the duration or distance (e.g. `S17 Easy Run 35'`, `S17 Easy Run 40' + Strides`).

### 2. Preview, then push

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/garmin_workouts.py push <spec.json> --dry-run
uv run ${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/scripts/garmin_workouts.py push <spec.json>
```

Run the dry-run first and check it matches the plan; push for real only when the task says the athlete agreed, otherwise return the preview to the coach. The push first removes every managed workout dated before today (unscheduled from the calendar and deleted from the workout library - the recorded activity stays), then replaces any managed workout already on the same date **and of the same sport**, so pushing a revised week never leaves duplicates and a strength session never removes the run of the same day. Only workouts carrying the `[running-coach-ai]` marker in their description are ever touched; workouts the athlete made by hand stay.

Other commands: `cleanup [--before YYYY-MM-DD] [--dry-run]` removes past managed workouts without pushing, `list` shows the managed workouts in the calendar.

## Notes on the run/walk time split

Garmin doesn't expose a simple "time spent running" / "time spent walking" field on the activity summary. `scripts/garmin_sync.py` estimates it from second-by-second speed samples (`get_activity_details`), classifying each sample against `WALK_SPEED_THRESHOLD_M_S` (1.85 m/s, ~9:00/km) - at or above that speed counts as running, below counts as walking. This is a heuristic: a slow jog recovery between reps will register as "walk time" too. Adjust the threshold constant if it's misclassifying for this athlete's paces.

## Notes on laps

Laps are fetched for every activity and shown whenever there's more than one (a single lap just means "the whole activity", nothing to break down). This works whether the laps come from a structured Garmin Connect workout or from the athlete manually pressing lap between reps during a free-form fartlek session - both cases produce multiple `lapDTOs` entries.

## Files

- **scripts/garmin_sync.py**: Standalone script - logs in to Garmin Connect, fetches a week of activities, drops stray blips, pulls lap splits and a run/walk split for each, and writes `training-log/week-{n}.md`, keeping the coach's `## Coach Review` section at the end of an existing file. Run with `--help` for all options. No database or external services are used; it depends only on `garminconnect` and `python-dotenv`.
- **scripts/garmin_sync_weeks.py**: Continues `training-log/`'s week numbering forward in fixed 7-day (Monday-Sunday by default) blocks from the last synced week, re-syncing the current in-progress week too, and calls `garmin_sync.py` for each one. Needs `--start-date` only on the very first run (empty training-log). Also documents the week-start convention in `training-plan.md` if missing. Stdlib only - no extra dependencies. Run with `--dry-run` to preview without hitting Garmin, or `--help` for all options.
- **scripts/garmin_sync_health.py**: Fetches daily resting heart rate, overnight HRV, and daily sleep summaries, then writes rolling 7-day baselines to `health-log/daily-health.md`.
- **scripts/garmin_workouts.py**: Uploads planned workouts from a SPEC JSON to the Garmin Connect calendar (`push`), removes managed workouts whose day has passed (`cleanup`), lists them (`list`). Run with `--help` for all options.
- Dependencies are declared in each script (PEP 723) and installed by `uv run`.
- **`${CLAUDE_PLUGIN_ROOT}/templates/env.example`**: Template for the `GARMIN_EMAIL` / `GARMIN_PASSWORD` / `GARMINTOKENS` environment variables, copied to `.pheidippides/.env`.

## Running power

Garmin watches with wrist running power (e.g. the Forerunner 255) record it on every run. `power.threshold_watts` in `.pheidippides/training-zones.yaml` is estimated mainly from the power of Tempo blocks at threshold HR, which doesn't depend on endurance, with ~30' races or tests as confirmation. A ~1-hour race is not a threshold test while the long run is under 10-12 km: it is endurance-limited, so it can raise the threshold but never lower it. Power zones are calibrated on the athlete's own power/HR pairs, not generic tables, because wrist power stays high at slow paces. HR remains the decision metric for easy and long runs; power is secondary, for hills, short reps (HR lags) and race pacing. Garmin watts are not comparable with Stryd or other brands, and depend on the weight in the Garmin profile (`power.weight_kg` must match it).
