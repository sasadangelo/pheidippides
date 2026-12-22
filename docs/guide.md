---
title: User guide
---

# User guide

How to set up Pheidippides and live with it, season after season.

- [1. Install](#1-install)
- [2. Your training repository](#2-your-training-repository)
- [3. Onboarding](#3-onboarding)
- [4. The settings](#4-the-settings)
- [5. Garmin Connect](#5-garmin-connect)
- [6. The coaching loop](#6-the-coaching-loop)
- [7. The dashboards](#7-the-dashboards)
- [8. Closing a period](#8-closing-a-period)
- [9. Troubleshooting](#9-troubleshooting)

## 1. Install

You need:

- [Claude Code](https://claude.com/claude-code);
- [`uv`](https://docs.astral.sh/uv/), which runs the helper scripts and installs their Python
  dependencies by itself (`brew install uv`, or the installer on its site);
- a Git repository for your training data;
- optionally, a [Garmin Connect](https://connect.garmin.com) account.

```shell
claude plugin marketplace add sasadangelo/pheidippides
claude plugin install pheidippides@pheidippides --scope project   # from your training repository
```

`--scope project` writes `enabledPlugins` in the repository's `.claude/settings.json`, so the plugin
is on there only; `--scope user` has it in every project.

## 2. Your training repository

The plugin holds the coaches; your repository holds you. Create one (it can be empty) and open
Claude Code in it. After the onboarding it looks like this:

| Path | What it holds | Written by |
| --- | --- | --- |
| `CLAUDE.md` | starts every session with the running coach | onboarding |
| `athlete-profile.md` | who you are, and the decision log | running coach |
| `season-plan.md` | goals, races, macrocycles | running coach, with you |
| `training-plan.md` | the current macrocycle | running coach, with you |
| `training-log/week-N.md` | one page per week: runs with laps, HR, power and weather, your notes, the `## Coach Review` | sync, running coach |
| `health-log/` | resting HR, HRV, sleep, weigh-ins (`daily-health.md`), pains (`pain-log.md`) | sync, health coach |
| `nutrition-log/` | targets, food diary, summary, measurements | health coach |
| `strength-log/` | strength plan, monthly test, sessions | strength coach |
| `running-metrics-log/` | zones, threshold, VO2max, scores, economy, load, monthly profile | sync scripts |
| `coaching-log/` | topics that go beyond one week | running coach |
| `history/<year>/` | past years from Garmin, closed plans | sync |
| `docs/` | the dashboards (GitHub Pages) | running coach, scripts |
| `.pheidippides/` | `config.yml`, `training-zones.yaml`, `.env` | onboarding, sync |

The athlete-facing files are written in your language; file names, scripts and watch workout
names stay in English.

A real one, to see what each file looks like after a few months of coaching:
[pheidippides-athlete](https://github.com/sasadangelo/pheidippides-athlete), the author's own
training (in Italian), with its [dashboards](https://sasadangelo.github.io/pheidippides-athlete/).

## 3. Onboarding

```text
/pheidippides:running-coach let's start
```

The coach first sets up the repository (it asks before writing): `.pheidippides/` with
`config.yml` and `training-zones.yaml` from the plugin's
[templates](https://github.com/sasadangelo/pheidippides/tree/main/templates), the credentials
template as `.pheidippides/.env`, a `.gitignore` and `CLAUDE.md`. Then it builds your profile **one
section at a time**: personal data, body measurements, devices and platforms, a first sync of the
last 3-4 weeks, gear, running history, goals, availability and life, health, strength, coaching
preferences. Older history comes in later sessions, a year at a time.

Next come the **season plan** (priority, long-term goals, goal races, macrocycles) and the first
**training plan** (mesocycles, weeks, paces and HR).

## 4. The settings

### `.pheidippides/config.yml`

| Field | What it is |
| --- | --- |
| `athlete.language` | the language the coaches speak |
| `site.dir` | the dashboards' folder (default `docs`) |
| `site.url` | the site's address, e.g. `https://<user>.github.io/<repository>/` |
| `site.repo_url` | links from the dashboards to the repository's files, e.g. `https://github.com/<user>/<repository>/blob/main/`; empty = relative links |
| `periods` | the macrocycles, oldest first: `number`, `plan` (the plan file), `subtitle`, `races`, `race_dates`; a closed period also has `threshold_sec_per_km`, frozen |
| `progress.rep_bands`, `progress.tempo_band` | the current bands every rep and Tempo lap is judged against on the progress page (default Tempo band: threshold -8"/+12") |
| `progress.continuous_tempo_from` | `date` and `label` of the first continuous Tempo |
| `nutrition.post_run_weigh_ins_until`, `nutrition.diary_trial_from` | dates the nutrition page marks |

### `.pheidippides/training-zones.yaml`

HR max, the 7-day resting HR average, threshold HR, threshold pace (with its history), power
threshold, weight and zones. The sync updates the resting HR and the zones at every run;
**HR max changes only when you confirm a new value**, never from a single spike of the watch.

## 5. Garmin Connect

Put your credentials in `.pheidippides/.env` yourself (never in the chat):

```text
GARMIN_EMAIL=you@example.com
GARMIN_PASSWORD=your-password
```

The first login may ask for an MFA code: run the sync once in a terminal from the repository,
`uv run <plugin>/skills/platform-sync/scripts/garmin_sync_weeks.py --start-date YYYY-MM-DD`, and
enter it. The session token is cached in `~/.garmin-running-coach-tokens`, so later syncs don't
ask again.

The watch workouts carry a `[running-coach-ai]` marker: only those are ever replaced or removed;
the workouts you make by hand stay.

## 6. The coaching loop

- **After every run**: say how it went, or `/pheidippides:platform-sync`. The coach syncs, reads
  the session, asks one question at a time and writes its review under `## Coach Review` in the
  week's log.
- **At the end of the week**: "let's review the week". The coach reviews the week, confirms the
  next one and, when you agree, pushes it to the watch.
- **Whenever the body or life says so**: illness, pain, travel, missed sessions. The coach adapts
  the plan at the smallest scope that solves the problem.
- **Around a race**: taper, strategy, race-morning check, analysis and recovery.
- **Health, sleep, food, pains**: just say it ("I slept badly", "I ate…", "my calf hurts"): the
  health coach answers.
- **Strength**: "monthly test", "prepare Friday's strength", "how did the strength go".

## 7. The dashboards

The coach updates them after every review; "update the dashboard" does it on request. The pages:

| Page | What it shows |
| --- | --- |
| `index.html` | your home, with links to the others |
| `dashboard-pN.html` | the results of period N: volume, sessions, paces, endurance, power, RPE, load, commentary, next sessions |
| `piano-pN.html` and `piano-pN/` | the plan week by week, one page per session with laps and reviews |
| `progressi.html` | progress by session type (long, easy, Tempo, intervals, races) |
| `salute.html`, `nutrizione.html` | health and nutrition, by the health coach |

To publish them, push the repository to GitHub and turn on Pages for the `docs/` folder
(Settings → Pages → Deploy from a branch → `main`, `/docs`). The coach commits and pushes only
when you ask.

## 8. Closing a period

When a macrocycle ends, the coach archives its plan under `history/<year>/training-plan-pN.md`,
writes the new one in `training-plan.md`, and updates `periods` in `config.yml`: the closed period
gets its plan's new path and its frozen threshold, and the new one is added last. The closed
dashboard stays as an archive.

## 9. Troubleshooting

| Problem | What to do |
| --- | --- |
| "No .pheidippides/ folder here or above" | run Claude Code from your training repository, or run the onboarding |
| `uv: command not found` | install [uv](https://docs.astral.sh/uv/) |
| Garmin 401 right after "Logging in..." | the cached token is stale: delete `~/.garmin-running-coach-tokens` and sync again |
| The first sync stops on MFA | run it once in a terminal (section 5) |
| A skill is not found | `/reload-plugins`, or check `claude plugin list` |
