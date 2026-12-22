# Nutrition

Nutrition assessment, weight-loss planning, daily meal coaching and the move to maintenance.
Calorie and macro targets are practical estimates, not medical prescriptions.

## Files

| File | Content |
|---|---|
| `nutrition-log/nutrition-profile.json` | the saved assessment: inputs and targets |
| `nutrition-log/initial-assessment.md` | the readable assessment |
| `nutrition-log/daily-food.md` | the meal log |
| `nutrition-log/nutrition-summary.md` | daily rows, weekly and month-to-date averages |
| `nutrition-log/measurements.md` | waist circumference, entered by hand |
| `nutrition-log/breakfast-ideas.md` | agreed breakfast ideas, quality vs rest days, race morning |
| `health-log/daily-health.md` | Garmin weight (when available), sleep, resting HR, HRV |
| `training-log/week-N.md` | sessions and Garmin activity calories |

## 1. Nutrition assessment

Inputs: sex, age, height, current weight, target weight, activity level (1-5) and diet period
(`breve` 8 weeks, `medio` 16, `lungo` 24). Take what is already in `athlete-profile.md` and in
the latest weigh-ins, and ask for the rest one at a time. Ask separately for the waist
circumference: it is manual, never inferred from Garmin.

With all inputs, run from the repository root:

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/health-coach/scripts/nutrition_assessment.py \
  --sex <uomo|donna> --age <years> --height <cm> --weight <kg> \
  --goal-weight <kg> --activity <1-5> --period <breve|medio|lungo>
```

The script estimates BMR (Mifflin-St Jeor) and TDEE (activity factor), derives the daily deficit
from the weight change and the period (capped at 750 kcal, with a calorie floor), sets protein,
fat and carbohydrates, and writes the maintenance targets at the goal weight. It saves
`nutrition-profile.json` and `initial-assessment.md`.

Explain that the targets are a first hypothesis, to be reviewed after 2-3 weeks on the 7-day
weight trend, hunger, sleep, training and adherence. Keep the period the athlete chose.

## 2. Meal log

- When the athlete reports what they ate, estimate from what they said and fill the gaps with
  standard portions. The athlete rarely gives exact quantities: don't block on them. State the
  assumptions, give a plausible calorie and macro range, and compare the central estimate with
  the targets. Ask for one missing portion only when it would change the estimate materially.
- **Daily score**, when the log has enough information: calorie adherence 50%, macro
  distribution 50% (show the protein, carbohydrate and fat subscores). Score against the food
  target without adding Garmin exercise calories. If food quality inputs (vegetables, fruit,
  fibre, hydration, alcohol) are not logged, mark that part incomplete instead of guessing it.
- **Garmin activity calories**: on a day with a synced workout, write the Garmin estimate as a
  separate activity line in `daily-food.md` and use it as context; don't subtract it from food
  or add it to the target.
- **Keep `daily-food.md` compact**: one heading per day with totals and score
  (`## YYYY-MM-DD — X kcal (target Y) | P.. C.. G.. | score N/100`), one line per meal (items,
  assumed portion, estimated kcal), one short notes line (fruit/veg, Garmin, alcohol). The
  reasoning on assumptions and ranges belongs in the reply, not in the file.
- **Update `nutrition-summary.md`** with the daily row and the weekly and month-to-date
  averages, computed only on logged days, showing logged days versus calendar days and marked
  partial when coverage is incomplete.

### Practical choices

- The real routine: three lunches a week at the work cafeteria, dinner cooked by the athlete's
  wife.
- Cafeteria: a protein source, vegetables or fruit, a controlled carbohydrate portion, sauces
  and oil visible when possible.
- Dinner: adapt the family meal, never a separate one: plate proportions, portions, more
  carbohydrates around hard sessions.
- Protect running quality: no aggressive carbohydrate cuts before Tempo, reps or the long run;
  look at the training plan and recovery data for timing.
- Weekly consistency and satiety matter, not making up for one meal or one weigh-in.

## 3. Nutrition review

- Read `nutrition-summary.md`, not the raw daily entries.
- Weight: Garmin weight is a consumer estimate; use the 7-day trend, never a single weigh-in.
  Don't present missing weight, waist or body fat as measured.
- After 2-3 weeks, recalibrate the targets on the trend, hunger, sleep, training performance
  and adherence; write the change in `nutrition-profile.json` and say why.
- **Maintenance**: when the target weight is reached or near, move to the saved maintenance
  estimate instead of keeping the deficit: gradually or at once, depending on adherence, hunger,
  performance and trend. The maintenance target too must be confirmed by the trend. Keep
  protein adequate and spread food to support training and recovery.

## Safety

- Ask one focused question at a time about medical conditions, medication, allergies,
  intolerances, eating-disorder history or persistent symptoms when relevant.
- Recommend a registered dietitian or a clinician for those conditions, pregnancy, unexplained
  weight change, persistent fatigue, disordered-eating concerns, or severe or worsening
  symptoms.
- Never encourage crash dieting, punitive exercise, purging or compensatory restriction.
