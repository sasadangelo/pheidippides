# Dashboards

The health coach owns two pages of the project site, the athlete's second channel after the
chat. They must say the same thing as the latest reply, with the same numbers.

| Page | What it shows | Data |
|---|---|---|
| `docs/salute.html` | resting HR and HRV with their 7-day range and the races, sleep (last 60 nights), the pain traffic light per site | `health-log/daily-health.md`, `health-log/pain-log.md` |
| `docs/nutrizione.html` | weight with the 12-week trend and the goal, calories of the closed days against the target and the intake the weight trend implies, macros as % of target, weekly averages, waist, the complete-diary trial and the habits | `nutrition-log/nutrition-summary.md`, `nutrition-profile.json`, `measurements.md`, the `## Weight` section of `health-log/daily-health.md` |

Weight lives in Nutrizione: it is the outcome of the nutrition plan, not a recovery signal.

## How to update

1. **Data first, in the logs**: the pages are generated, never edited by hand. Charts and tables
   read the files above; a value that is wrong on the page is fixed in its log.
2. **Commentary**: when a run changes the verdict (a recovery or sleep check, a pain check, a
   closed meal-log day that moves the picture, a nutrition review), add a `## YYYY-MM-DD` entry
   at the top of `health-log/dashboard-commentary.md` (Salute) or
   `nutrition-log/dashboard-commentary.md` (Nutrizione). The first paragraph is the only visible
   part: two or three sentences, the verdict in the coach's voice. Then `### Da tenere d'occhio`
   or similar with short bullets. Older entries stay below, folded on the page.
3. **Rebuild** both pages: `python3 .claude/scripts/build_health_pages.py` (templates
   `.claude/scripts/health_template.html` and `nutrition_template.html`; style and chart helpers
   come from `progress_template.html`).
4. In the reply for the running coach, say the pages were rebuilt. Commit and push only when the
   athlete asks.

## Conventions the script relies on

- Pain log: one row per check; an episode closes with a row whose 0-10 cell is "0, risolto". The
  site is the text of "Where" before the first parenthesis: keep it identical across checks.
- Nutrition summary: a day in progress has "In corso" in its state (or "fino al ..." in its
  calories) and is left out of averages and charts.
- Every weigh-in is fasting (the athlete always weighs before breakfast). Those up to 2026-11-27 are drawn hollow
  because they were often taken after the morning run, slightly lower (`POST_RUN_WEIGH_INS_UNTIL` in the script).
- Eating control started in August 2026; 2026-12-07 is the start of the complete diary and the calorie target
  (`calorie_target_start_date`, `diary_start_date` in `nutrition-profile.json`), not the start of the diet.
