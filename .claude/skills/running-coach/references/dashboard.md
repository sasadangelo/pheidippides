# Dashboard

The dashboards are the coach's second channel to the athlete: the chat is the conversation, the
dashboards are what the athlete can open any time to see where they are, what the coach thinks
and what comes next. They must say the same thing as the latest review, with the same numbers.

## The pages

All in `docs/`, published on the project site (GitHub Pages):

| Page | What it shows | How it is updated |
|---|---|---|
| `docs/dashboard.html` | the plan dashboard: plan, volume, sessions, paces, aerobic endurance, power, RPE, monthly profile, CTL/ATL/TSB, ACWR, coach commentary, next sessions | edited in place by the coach |
| `docs/progressi.html` | progress by session type (long, easy, Tempo, intervals, races) | generated: `python3 .claude/scripts/build_progress.py` (template `.claude/scripts/progress_template.html`) |
| `docs/piano-p1.html` | the current plan week by week: planned sessions, activities with the athlete's notes, session reviews and the week review | generated: `python3 .claude/scripts/build_plan_page.py` (from `training-plan.md` and `training-log/week-*.md`) |
| `docs/index.html` | the site home | only when the project's features change |

## When to update

| After | What changes |
|---|---|
| **Session review** | the session in "Sedute" (and "Ritmi" or "Resistenza aerobica" if it is a Tempo, reps or long run), RPE, a short line in the coach commentary, "Prossime sedute" if Adapt changed something; rebuild `progressi.html` and `piano-p1.html` |
| **Week review** | everything: header (week closed, volume, date), volume, sessions, paces, endurance, power, RPE, load and ACWR, coach commentary, next week's sessions; rebuild `progressi.html` and `piano-p1.html` |
| **Adapt** | "Prossime sedute" and the plan section, with the reason in the commentary |
| **Training planning** | the plan section (new macrocycle, phases, goal race), the pace table, the next sessions |
| **End of month** | the monthly profile (`health-log/monthly-profile.md` and `.svg`, rebuilt by the sync) |
| **Race** | header, the race in "Sedute", paces if they changed, the commentary |

## How to update `dashboard.html`

1. **Data first, from the files**, never invented or estimated in the page:
   - plan, phases, paces: `training-plan.md`;
   - sessions, volume, RPE, power: `training-log/week-*.md` (including `## Coach Review`);
   - load: run `python3 .claude/scripts/calculate_training_load.py`, then read
     `health-log/training-load.md` (CTL, ATL, TSB, ACWR; ACWR is read as risk only once the
     history is long enough);
   - endurance, economy, threshold, VO2max: the files in `health-log/`;
   - monthly profile: `health-log/monthly-profile.svg`, embedded.
2. **Edit in place**: keep the existing sections and their order; change only what the event
   above changes. Don't regenerate the page from scratch.
3. **Coach commentary**: the same verdict and focus given in the chat, in the coach's voice,
   short: what went well, what to watch, the one or two things for the next days. Decision
   metrics decide; laboratory metrics are shown as trends, and said to be so.
4. **Header and footer**: the plan, where we are (e.g. "S13 chiusa (3/3, 21.2 km)") and
   "aggiornato al <date>"; the footer's generation date.
5. **Rebuild `progressi.html`** with `build_progress.py` and **`piano-p1.html`** with
   `build_plan_page.py` whenever the training log, a Coach Review or the plan changed.

## Style

- The same style as `progressi.html`: CSS from `.claude/scripts/progress_template.html` (light
  and dark tokens, system font, summary tiles, cards, HTML tables, charts coloured with
  `--s1`/`--s2`/`--grid`/`--axis`). No Tailwind, no retro themes, no ASCII charts.
- Text in the athlete's language (Italian).
- The pages link to each other: the dashboard header links to `progressi.html` ("Progressi per
  tipo di seduta →") and to the home, `progressi.html` links back ("← Dashboard del piano").
- It must read well on a phone: tables scroll horizontally inside their card, the page never
  does.

## Publishing

The site updates when `docs/` is committed and pushed. Commit and push only when the athlete
asks; otherwise say the pages are updated locally and ready to publish.
