# Pheidippides 🏃 — The AI running coach, inside Claude Code

<p align="center">
  <img src="docs/icon.png" alt="Pheidippides, AI running coach: a young Greek runner with a laurel wreath, winged sandals and a headset" width="280">
</p>

Pheidippides is a team of AI coaches (running, health, strength) that follows my running with one clear goal: **better health**. Races come after, as a bonus.

The project runs in [Claude Code](https://claude.com/claude-code). Each coach is an agent with its own role and its own data; the data come from Garmin Connect, from markdown logs and from my notes after every session.

<p align="center">
  <a href="https://code.claude.com"><img src="https://img.shields.io/badge/Claude%20Code-agents%20and%20skills-D97757?style=flat-square" alt="Claude Code"></a>
  <a href="https://connect.garmin.com"><img src="https://img.shields.io/badge/Garmin-Connect-007CC3?style=flat-square&logo=garmin&logoColor=white" alt="Garmin Connect"></a>
  <a href=".claude/skills/platform-sync/requirements.txt"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="teoria/README.md"><img src="https://img.shields.io/badge/theory-18%20chapters-b8932a?style=flat-square" alt="Theory: 18 chapters"></a>
</p>

<p align="center">
  <a href="#where-to-start">Where to start</a> ·
  <a href="#the-coaches">The coaches</a> ·
  <a href="#the-tools">The tools</a> ·
  <a href="#how-to-use-it">How to use it</a> ·
  <a href="#the-theory">The theory</a> ·
  <a href="https://sasadangelo.github.io/pheidippides/">Site</a>
</p>

> **Health first, performance second.** When health and performance clash, health always wins.

### Why Pheidippides
In 490 BC Pheidippides (Fidippide in Italian) ran from Marathon to Athens to announce the victory, and according to legend he died as soon as he arrived. It is the myth behind the marathon, and also a reminder: this coach does the opposite. It builds the base patiently, increases **one thing at a time** and stops before the body has to ask, because the goal is to keep running for years.

## Where to start

The coaching files are written in Italian, the athlete's language; skills, scripts and workout names are in English.

| | |
|---|---|
| 🏃 **The current plan** | [training-plan.md](training-plan.md): Training Plan (Period 2), 14 weeks (7 Dec 2026 - 13 Mar 2027) toward the CorriFregene 10K (14 Feb, as close to 1 hour as possible) and the Acea 5K (13 Mar, under 30' with a margin). Period 1 is archived in [history/2026/](history/2026/training-plan-p1.md) |
| 🎯 **The long-term goals** | [season-plan.md](season-plan.md): from a sub-1h 10K to the first half marathon, with estimated probabilities and realistic ceilings |
| 📊 **The dashboards** | on the [site](https://sasadangelo.github.io/pheidippides/) (sources in [docs/](docs/)): the [Period 2 results dashboard](https://sasadangelo.github.io/pheidippides/dashboard-p2.html) and [week-by-week plan](https://sasadangelo.github.io/pheidippides/piano-p2.html), the [progress by session type](https://sasadangelo.github.io/pheidippides/progressi.html), the health coach's [health](https://sasadangelo.github.io/pheidippides/salute.html) and [nutrition](https://sasadangelo.github.io/pheidippides/nutrizione.html) pages, and Period 1 in the archive ([dashboard](https://sasadangelo.github.io/pheidippides/dashboard-p1.html), [plan](https://sasadangelo.github.io/pheidippides/piano-p1.html)): volume, sessions, paces, aerobic endurance, monthly profile, training load; recovery, sleep, pains, weight and food diary |
| 📚 **Theory and notes** | [teoria/](teoria/README.md): what I learn, with myself as the test subject (an N=1 experiment) |

## The coaches

The running coach is the main agent ([CLAUDE.md](CLAUDE.md), loaded automatically by Claude Code), with its operating modes in its skill. The health coach ([.claude/skills/health-coach/](.claude/skills/health-coach/), modes: recovery, sleep, nutrition, pain) and the strength coach ([.claude/skills/strength-coach/](.claude/skills/strength-coach/), modes: monthly test, strength plan, session review) each have their own skill and run in their own subagent ([.claude/agents/](.claude/agents/)). The platform sync runs in a subagent too ([.claude/agents/platform-sync.md](.claude/agents/platform-sync.md)). They start with a command or simply by talking to them.

| Coach | What it looks after | How to start it |
|---|---|---|
| 🏃 **Running coach** | onboarding, season plan and macrocycle plan (5K, 10K, half, marathon), feedback after every session, weekly review, plan adaptation, races (strategy, race-morning check, analysis and recovery), dashboard updates | `/running-coach`, "how did the week go?", "race strategy" |
| ❤️ **Health coach** | recovery and well-being (resting HR, HRV, symptoms, when to ease off), sleep and how it affects training, nutrition (first assessment, calorie and macro plan, food diary, weight, maintenance), pains and niggles (traffic light, pain log) | `/health-coach`, "how am I recovering?", "how did I sleep?", "I ate...", "it hurts..." |
| 💪 **Strength coach** | strength (calisthenics, dumbbells, park bars), mobility, proprioception and stretching: a monthly test with the FS and MCS indices, sessions planned around the runs, session reviews, strength workouts on the watch | `/strength-coach`, "prepare the strength session", "monthly test" |

## The tools

| Skill | What it does |
|---|---|
| [platform-sync](.claude/skills/platform-sync/SKILL.md) | runs in its own subagent and returns only a summary. From Garmin Connect ([garmin.md](.claude/skills/platform-sync/references/garmin.md)) it downloads the runs into [training-log/](training-log/) (one page per week, with laps, run/walk, HR, IF/TSS) and the daily health data into [health-log/daily-health.md](health-log/daily-health.md), computes all the metrics, and sends the workouts to the watch |

### The metrics
From the Garmin data, at every sync:

| Metric | What it measures | Log |
|---|---|---|
| HR zones (Karvonen) | zones updated with the resting HR of the last 7 days | [heart-rate-zones.md](running-metrics-log/heart-rate-zones.md) |
| Decoupling | aerobic durability of the long run (HR/pace drift) | [aerobic-decoupling.md](running-metrics-log/aerobic-decoupling.md) |
| Endurance Score (ES) | aerobic endurance of the long runs | [endurance-score.md](running-metrics-log/endurance-score.md) |
| Capacity Score (CS) | how long threshold is held, in Tempo runs of 20'+ and in races (a race CS is compared only with races) | [capacity-score.md](running-metrics-log/capacity-score.md) |
| Estimated VO2max | from the HR/pace relationship (ACSM + Swain) | [vo2max.md](running-metrics-log/vo2max.md) |
| Threshold pace | from Tempo runs and races (Friel, Daniels' VDOT) | [threshold.md](running-metrics-log/threshold.md) |
| Running economy | EF, mechanics (M) and RES in the long runs | [running-economy.md](running-metrics-log/running-economy.md) |
| CTL / ATL / TSB | fitness, fatigue and freshness (Banister model) | [training-load.md](running-metrics-log/training-load.md) |
| Monthly profile | every metric as an index, with a radar chart | [monthly-profile.md](running-metrics-log/monthly-profile.md) |

The metrics are split into **decision metrics** (HR, decoupling, pains, sleep, resting HR and HRV, regularity of the reps), which drive the plan, and **lab metrics** (the others), read as trends over 4-8 weeks and never as the basis for tomorrow's session.

## Project structure

```
pheidippides/
├── CLAUDE.md                   # the running coach (main agent), loaded by Claude Code
├── athlete-profile.md          # the athlete's profile
├── season-plan.md              # goals, races and macrocycles of the season
├── training-plan.md            # the current macrocycle (Period 2)
├── docs/                       # the site (GitHub Pages): home, dashboards and plan pages per period, progress
├── training-log/               # one page per week (from Garmin)
├── coaching-log/               # the coach's notes, week by week
├── health-log/                 # daily health, pain log
├── strength-log/               # strength and mobility plan, monthly test, session log
├── running-metrics-log/        # running metrics: threshold, VO2max, economy, ES, CS, load, HR zones, monthly profile
├── nutrition-log/              # profile, measurements, food diary
├── history/                    # Garmin history since 2016, one analysis per year, closed plans
├── teoria/                     # theory notes (N=1 experiment, in Italian)
└── .claude/
    ├── agents/                 # subagents: platform-sync, health-coach, strength-coach
    ├── skills/                 # running-coach (with its modes), platform-sync (Garmin scripts), health-coach, strength-coach
    ├── scripts/                # HR zones, training load, plan and progress pages
    └── training-zones.yaml     # HR max, resting HR, threshold HR and pace
```

## How to use it

**Setup (once):**
```bash
pip install -r .claude/skills/platform-sync/requirements.txt
cp .claude/skills/platform-sync/.env.example .claude/skills/platform-sync/.env
# then put GARMIN_EMAIL and GARMIN_PASSWORD in the .env file
```

**The weekly loop**, in Claude Code:
1. `/platform-sync` after every run: downloads the data, updates zones and metrics.
2. The **running coach** gives its feedback on the session; at the end of the week, `/running-coach` for the full review.
3. When needed, the other coaches: health, sleep, nutrition, pains, strength.
4. "update the dashboard" for the big picture (the coach also does it after every review).

## The theory

In the [teoria/](teoria/README.md) folder I collect what I learn along the way, with a fixed method: **the principle, what science says, what happened to me, what applies to everyone**. Observations start in the [experiment log](teoria/esperimenti.md) and become chapters once they are solid. The chapters are in Italian:

1. [The ingredients of success](teoria/01-ingredienti-del-successo.md)
2. [The principles of training](teoria/02-principi-allenamento.md)
3. [Where energy comes from (and why it pays to start slow)](teoria/03-energia-partire-piano.md)
4. [Schools of thought](teoria/04-scuole-di-pensiero.md)
5. [Paces, zones and sessions](teoria/05-ritmi-zone-sedute.md)
6. [The structure of a session](teoria/06-struttura-seduta.md)
7. [Easy running](teoria/07-corsa-lenta.md)
8. [Mobility and proprioception](teoria/08-mobilita-propriocezione.md)
9. [Stretching](teoria/09-stretching.md)
10. [Post-run stretching exercises](teoria/10-esercizi-stretching-post-corsa.md)
    - 10b. [Stretching exercises on the mat](teoria/10b-esercizi-stretching-tappetino.md)
11. [Strides](teoria/11-allunghi.md)
12. [Short reps (R)](teoria/12-ripetute-brevi.md)
13. [Long reps (I)](teoria/13-ripetute-lunghe.md)
14. [Threshold running](teoria/14-corsa-soglia.md)
15. [VDOT: one number for races and paces](teoria/15-vdot.md)
16. [Periodization: from the session to the season](teoria/16-periodizzazione.md)
17. [Running drills](teoria/17-drills.md)
18. [Strength for runners](teoria/18-forza.md)

## Disclaimer

This is a personal project. The coaches are AI tools, not doctors: estimates and metrics have margins of error, and symptoms such as persistent pain, palpitations, dizziness or chest discomfort should always be checked by a professional.
