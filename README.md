<img src="docs/assets/hero.svg" width="100%" alt="Pheidippides, the AI running coach for Claude Code: you type /pheidippides:running-coach how did it go? and the run is synced from Garmin; the coach reads the Tempo lap by lap, 6:15, 6:18 and 6:24 per km, checks it against the plan, asks how the last kilometre felt, hears 'heavy legs, breathing fine', adapts Thursday's Tempo to 3.5 km at the same pace, sends it to the watch and updates the dashboard.">

<h1 align="center">Pheidippides 🏃</h1>

<p align="center">
  <b>Your AI running coach, inside <a href="https://code.claude.com">Claude Code</a>.</b><br>
  A team of coaches that plans your season, reviews every run with you and keeps you healthy.
</p>

<p align="center">
  <a href="#see-it-in-action">Demo</a> ·
  <a href="#install">Install</a> ·
  <a href="#get-started">Get started</a> ·
  <a href="#the-coaches">The coaches</a> ·
  <a href="#a-week-with-pheidippides">A week</a> ·
  <a href="#the-metrics">Metrics</a> ·
  <a href="#your-repository">Your repository</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="https://sasadangelo.github.io/pheidippides/">Site</a>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-0.1.1-1b2a52?style=flat-square" alt="Version 0.1.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-b8892a?style=flat-square" alt="MIT license"></a>
  <a href="https://code.claude.com/docs/en/plugins"><img src="https://img.shields.io/badge/Claude%20Code-plugin-D97757?style=flat-square" alt="Claude Code plugin"></a>
  <a href="docs/development.md#5-scripts"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="https://connect.garmin.com"><img src="https://img.shields.io/badge/platform-Garmin%20Connect-007CC3?style=flat-square&logo=garmin&logoColor=white" alt="Platform: Garmin Connect"></a>
</p>

**Pheidippides is a running-coach plugin for Claude Code.** It coaches one athlete over months
and years: it gets to know you, builds your season with you, splits it into macrocycles,
mesocycles and weeks, reviews every run and every week against your data and your own words,
adapts the plan when the body or life says so, and pushes the next sessions to your watch.

What you get:

- **A coach that remembers.** Every decision rests on what you actually ran and on what was
  agreed before, written in your own repository: a profile, a season plan, a training plan, a
  log page per week and a decision log. Nothing is a fresh guess.
- **A review after every run.** The coach syncs the data, reads the session against the plan
  (heart rate for easy runs, pace and regularity for Tempo and reps), asks how it felt, one
  question at a time, and says what comes next.
- **Health first.** A health coach reads resting HR, HRV and sleep as trends, follows every pain
  with a traffic light, and coaches nutrition (targets, food diary, weight trend). It never
  diagnoses: persistent or worrying symptoms go to a professional.
- **Strength that serves running.** A strength coach runs a monthly strength and mobility test,
  plans the sessions around the quality runs and reviews each one.
- **Garmin in, workouts out.** Runs with laps, power, RPE and weather; resting HR, HRV and sleep
  every day; structured workouts with pace ranges on the watch calendar.
- **Metrics with a role.** Decision metrics drive the plan; lab metrics (VO2max, economy,
  Endurance and Capacity Score, CTL/ATL/TSB) are read as trends, never as tomorrow's session.
- **Dashboards.** A site with the period's results, the plan week by week, progress by session
  type, health and nutrition, ready for GitHub Pages.

> In 490 BC Pheidippides ran from Marathon to Athens to announce the victory and, as the legend
> goes, died as soon as he arrived. His coach does the opposite: it builds the base patiently,
> changes **one thing at a time** and stops before the body has to ask, because the goal is to
> keep running for years.

## See it in action

The live dashboards of a real athlete coached by Pheidippides, rebuilt after every review. The pages
are in Italian for now; an English version is planned.

| Dashboard | What it shows |
| --- | --- |
| 🗓️ [The plan, week by week](https://sasadangelo.github.io/pheidippides-athlete/piano-p2.html) | Every week of the macrocycle: the planned sessions, what was actually run, the athlete's notes and the coach's review of each run. |
| 📊 [Results dashboard](https://sasadangelo.github.io/pheidippides-athlete/dashboard-p2.html) | What the plan is producing: goal races, weekly volume against the plan, every session, paces, load, the coach's commentary and the next sessions, with the progress by session type one click away. |
| ❤️ [Health](https://sasadangelo.github.io/pheidippides-athlete/salute.html) | Resting HR, HRV and sleep against their 7-day range, the pain traffic light and the health coach's commentary. |
| 🥗 [Nutrition](https://sasadangelo.github.io/pheidippides-athlete/nutrizione.html) | Weight and its trend toward the goal, calories and macros from the food diary, week by week. |

All of them start from the athlete's [home page](https://sasadangelo.github.io/pheidippides-athlete/); the data behind them are in
[the athlete's training repository](https://github.com/sasadangelo/pheidippides-athlete).

## Install

<img src="docs/assets/install.svg" width="100%" alt="Installing Pheidippides in Claude Code: you type claude plugin marketplace add sasadangelo/pheidippides, then claude plugin install pheidippides@pheidippides; the four coaches appear, running-coach, health-coach, strength-coach, platform-sync, with their three agents and the scripts for sync, metrics, zones and dashboards, and the first command is /pheidippides:running-coach let's start, which gets to know you and then plans your season.">

You need [Claude Code](https://claude.com/claude-code), a Git repository for your training data
(a new, empty one is fine), and [`uv`](https://docs.astral.sh/uv/) to run the helper scripts: it
installs their Python dependencies by itself. A [Garmin Connect](https://connect.garmin.com)
account is optional: without it you log your runs by hand or in the chat.

```shell
claude plugin marketplace add sasadangelo/pheidippides
claude plugin install pheidippides@pheidippides
```

Add `--scope project` to the install, run from your training repository, to enable it for that
repository only.

## Get started

<img src="docs/assets/onboarding.svg" width="100%" alt="Pheidippides' onboarding: you type /pheidippides:running-coach let's start; the coach sets up .pheidippides/config.yml, then goes through the profile one section at a time, from personal data to coaching preferences, syncs the last four weeks of runs from Garmin into training-log, learns your devices, history, goal, available time and health, and writes athlete-profile.md.">

In your training repository:

```text
/pheidippides:running-coach let's start
```

The onboarding sets up the repository (a `.pheidippides/` folder with your settings and zones, a
`.gitignore` that keeps your credentials out, a `CLAUDE.md` that makes every session start with
the coach), then builds your profile one section at a time: personal data, body measurements,
devices, a first sync of the last weeks, gear, running history, goals, availability, health,
strength and coaching preferences. Then:

```text
let's plan the season
```

and the coach goes on from there: `onboarding → season plan → training plan → a review after
every run → a week review → the next week on the watch`.

## The coaches

Four skills, one team. The running coach talks to you; the others work in their own subagents
and hand back a short reply, so raw data never fill the conversation. They also start on their
own when a request matches them ("how did I sleep?", "I ate…", "my calf hurts").

<details>
<summary><b>🏃 Running coach</b>: <code>/pheidippides:running-coach</code> (8 modes)</summary>
<br>

| Mode | When | What it does |
| --- | --- | --- |
| Onboarding | first session | sets up the repository, builds the profile, runs the first sync |
| Season planning | after onboarding, at the end of a season | priority, long-term goals, goal races, macrocycles |
| Training planning | before each macrocycle | mesocycles, weeks, paces and HR from the latest race or test |
| Session review | after every run or race | the session against the plan and the health data, your feedback, what comes next |
| Week review | end of the week | volume, load, recovery, trends; the next week confirmed and pushed |
| Adapt | the body or life says so | the smallest change that solves the problem |
| Race | race week, race day, after | taper, strategy within the work already tested, analysis, recovery |
| Dashboard | after every review | the site, with the same numbers and verdict as the chat |

</details>

<details>
<summary><b>❤️ Health coach</b>: <code>/pheidippides:health-coach</code> (6 modes)</summary>
<br>

Recovery check, sleep check, nutrition assessment (calorie and macro targets), meal log, nutrition
review (weight trend, maintenance) and pain check (green, yellow or red light, a pain log followed
to its end). It never diagnoses, prescribes or encourages crash dieting.

</details>

<details>
<summary><b>💪 Strength coach</b>: <code>/pheidippides:strength-coach</code> (3 modes)</summary>
<br>

The monthly strength and mobility test (with the FS and MCS indices and left/right asymmetry), the
strength plan around the running week (home, gym or park bars) and a review of every session.
Strength never spoils a quality run.

</details>

<details>
<summary><b>⌚ Platform sync</b>: <code>/pheidippides:platform-sync</code></summary>
<br>

The data worker for Garmin Connect: syncs the missing weeks, daily health and sleep, the history
year by year, computes the metrics, refreshes the HR zones, pushes the week's workouts to the
watch (dry-run first, the real push only when you agree) and reads devices, gear and weigh-ins.

</details>

## A week with Pheidippides

<img src="docs/assets/week.svg" width="100%" alt="A week with Pheidippides: you type /pheidippides:running-coach let's review the week; the days light up one by one, a Tempo of 3 km at 6:19, an easy 6.2 km at HR 136, 6 reps of 400 m, a strength session, a long run of 10.4 km, with the health coach's HRV and calf checks on the rest days; the week is reviewed, 25.6 km of 25 planned with the load in range, and the next week, with Thursday's Tempo 500 m longer, goes on the watch.">

| When | You | The coach |
| --- | --- | --- |
| After a run | "how did it go?" or `/pheidippides:platform-sync` | syncs, reads the run, asks how it felt, writes the review in `training-log/week-N.md` |
| Any day | "how am I recovering?", "I ate…", "my knee hurts" | the health coach answers, with at most one question, and signals what should change |
| Strength day | "prepare Friday's strength" | the strength coach writes the session; it goes to the watch with the runs |
| Sunday | "let's review the week" | the week against the plan, one or two priorities, next week pushed to the watch |
| Any time | "update the dashboard" | rebuilds the pages from the files (it also does it after every review) |

## The metrics

From the Garmin data, at every sync:

| Metric | What it measures |
| --- | --- |
| HR zones (Karvonen) | zones updated with the resting HR of the last 7 days |
| Decoupling | aerobic durability of the long run (HR/pace drift) |
| Endurance Score (ES) | aerobic endurance of the long runs |
| Capacity Score (CS) | how long the threshold is held, in Tempo runs of 20'+ and in races |
| Estimated VO2max | from the HR/pace relationship (ACSM + Swain), time-decayed |
| Threshold pace | from Tempo runs and races (Friel; Daniels' VDOT for information) |
| Running economy | efficiency factor, mechanics and power-based effectiveness on the long runs |
| CTL / ATL / TSB, ACWR | fitness, fatigue, freshness and load ratio (Banister model) |
| Monthly profile | every metric as an index, with a radar chart |

**Decision metrics** (HR, decoupling, pains, sleep, resting HR and HRV, regularity of the reps)
drive the plan. **Lab metrics** (the others) are read as trends over 4-8 weeks.

## Your repository

The plugin holds the coaches; your repository holds you. Nothing about one athlete lives in the
plugin:

```
your-training/
├── CLAUDE.md                  # every session starts with the running coach
├── athlete-profile.md         # who you are, and the decision log
├── season-plan.md             # goals, races, macrocycles
├── training-plan.md           # the current macrocycle
├── training-log/              # one page per week, with the coach's reviews
├── health-log/                # resting HR, HRV, sleep, weigh-ins, pains
├── nutrition-log/             # targets, food diary, summary
├── strength-log/              # strength plan, monthly test, sessions
├── running-metrics-log/       # zones, threshold, VO2max, scores, load, monthly profile
├── coaching-log/              # topics that go beyond one week
├── history/                   # past years and closed plans
├── docs/                      # the dashboards (GitHub Pages)
└── .pheidippides/
    ├── config.yml             # periods, site, bands
    ├── training-zones.yaml    # HR max, resting HR, threshold, power
    └── .env                   # Garmin credentials, never committed
```

A real one: [pheidippides-athlete](https://github.com/sasadangelo/pheidippides-athlete), the
author's own training, with its [dashboards](https://sasadangelo.github.io/pheidippides-athlete/).

## FAQ

<details>
<summary><b>Is it a replacement for a doctor or a human coach?</b></summary>
<br>
No. The coaches are AI tools: estimates and metrics have margins of error, and symptoms such as
persistent pain, palpitations, dizziness or chest discomfort must be checked by a professional.
The health coach says so, and never diagnoses or prescribes.
</details>

<details>
<summary><b>Do I need a Garmin?</b></summary>
<br>
No. Garmin Connect is the platform supported today, with automatic sync and workouts on the
watch. Without it you write the runs in the log by hand or describe them in the chat; other
platforms are planned.
</details>

<details>
<summary><b>Where do my data go?</b></summary>
<br>
Into your own Git repository, on your machine. Your Garmin credentials stay in
<code>.pheidippides/.env</code>, which the onboarding keeps out of Git. Whether the repository and
its dashboards are public is your choice.
</details>

<details>
<summary><b>In which language does it speak?</b></summary>
<br>
In yours: the coaches answer in the language you write in (<code>athlete.language</code> in the
config). Skills, scripts and watch workout names are in English. The dashboards are in Italian for
now; other languages are planned.
</details>

<details>
<summary><b>Which training method does it follow?</b></summary>
<br>
Methods such as Daniels (VDOT, E/M/T/I/R paces), Friel (threshold HR) and the polarized 80/20 are
references: your own N=1 data decide. Progression is gradual, one change at a time, with recovery
weeks (3:1 by default, 2:1 or 1:1 when age, fatigue or life call for it).
</details>

## Documentation

- [User guide](docs/guide.md): install, onboarding, the repository, the settings, Garmin, the
  dashboards, troubleshooting.
- [Development](docs/development.md): how the plugin is built, edit mode, scripts, testing,
  releasing.
- [Roadmap](docs/roadmap.md): what comes next.
- [Changelog](CHANGELOG.md).

## License

[MIT](LICENSE) © Salvatore D'Angelo
