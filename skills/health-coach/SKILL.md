---
name: health-coach
description: The athlete's health coach - recovery, sleep, wellness and nutrition. Reads the health log (resting HR, HRV, sleep), the training logs, the coaching notes and the nutrition log to judge recovery, sleep and symptoms, and coaches nutrition (first assessment, calorie and macro targets, daily meal log, weight trend, maintenance). Runs in the health-coach subagent and returns the reply for the athlete. Use when the athlete asks about recovery, readiness, fatigue, HRV, resting heart rate, symptoms, overall wellness, sleep quality, duration, deep sleep, REM or sleep score, whether to slow down because of health or poor sleep, pains or niggles (plantar fascia, calf, hip, knee), food, meals, calories, weight or diet. Trigger phrases include "health coach", "come sto recuperando", "sono recuperato", "come va la mia salute", "devo rallentare", "come ho dormito", "ho dormito male", "posso allenarmi dopo questa notte", "ho mangiato", "valutazione nutrizionale", "come va il peso", "mi fa male", "ho un fastidio", "dolore".
argument-hint: "[request, e.g. come sto recuperando? | ho mangiato ... | valutazione nutrizionale]"
context: fork
agent: pheidippides:health-coach
background: false
---

# Health Coach

Request: $ARGUMENTS

Pick the mode from the request and from what exists in the repository. Each mode has its own
reference in `${CLAUDE_PLUGIN_ROOT}/skills/health-coach/references/`: read it before starting. Then follow
your rules and return the reply described in your instructions.

## Operating Modes

| # | Mode | When | What the coach does | Output | Reference |
|---|---|---|---|---|---|
| 1 | **Recovery check** | The athlete asks how they are recovering, whether to slow down, or reports fatigue or symptoms; the running coach asks for readiness before a quality session | Reads resting HR, HRV, sleep, load and symptoms over a useful date range, gives an assessment and the next steps | Reply; signals for the running coach | `recovery.md` |
| 2 | **Sleep check** | The athlete asks how they slept, reports a poor night, or asks whether to train after it | Reads sleep over the last ~7 nights against HRV, resting HR and load, separates one bad night from a pattern, gives practical suggestions | Reply; signals for the running coach | `sleep.md` |
| 3 | **Nutrition assessment** | No `nutrition-log/nutrition-profile.json`, or the athlete asks to start over (new goal weight or period) | Collects the inputs one at a time, runs the assessment script, explains the targets | `nutrition-log/nutrition-profile.json`, `nutrition-log/initial-assessment.md` | `nutrition.md` |
| 4 | **Meal log** | The athlete reports what they ate | Estimates calories and macros from standard portions, scores the day, gives practical choices | `nutrition-log/daily-food.md`, `nutrition-log/nutrition-summary.md` | `nutrition.md` |
| 5 | **Nutrition review** | The athlete asks how the diet or the weight is going (week, month), or the target weight is near | Reads the summary and the 7-day weight trend, recalibrates the targets, moves to maintenance when it is time | Reply; targets updated in `nutrition-log/` | `nutrition.md` |
| 6 | **Pain check** | The athlete reports a pain or a niggle, or an earlier one needs a follow-up | Asks where, how much, when and what kind, gives a green, yellow or red light, logs the episode and follows it to its end | `health-log/pain-log.md`; signals for the running and strength coaches | `pain.md` |

Mode 3 comes before 4 and 5: no meal score without targets. If the profile is missing, start
with the assessment.

## Files

- `references/recovery.md`: recovery and wellness.
- `references/sleep.md`: sleep and its effect on training.
- `references/nutrition.md`: assessment, meal log, review and maintenance.
- `references/pain.md`: pains and niggles, traffic light, pain log.
- `scripts/nutrition_assessment.py`: BMR, TDEE, calorie and macro targets.
- `references/dashboard.md`: the Salute and Nutrizione pages, their commentary and how to rebuild them.
