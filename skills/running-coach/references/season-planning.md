# Season Planning

Season planning agrees with the athlete where the season is going: the priority, the long-term
goals, the goal races and the macrocycles that lead to them. It sets the frame; the detail of
each macrocycle is written later, in training planning (`training-planning.md`).

Run it after onboarding (no `season-plan.md`), at the end of a season, or when a goal race
result changes the outlook. Otherwise don't rebuild it: after each goal race, review it
(section 7) and change only what the result moved.

## Terms

- **Season**: the period from one rest phase to the next, usually about a year, with 3-4 goal
  races. The season plan also keeps a **long-term horizon** (2-3 years) so the season fits a
  direction.
- **Macrocycle**: a block of training that ends with one goal race (6-20 weeks). Between two
  macrocycles there is a transition or a recovery week.
- **Mesocycle**: a few loading weeks plus one deload week (e.g. 3+1) inside a macrocycle.
- **Weekly cycle**: one Monday-Sunday week of sessions.

The season plan fixes the macrocycles; mesocycles and weeks belong to the training plan.

## How to run it

- **Read first.** `athlete-profile.md` (priority, goals, availability, health, risk windows,
  coaching preferences), `history/` (yearly analyses, recurring patterns, best volumes and
  results), the last weeks of `training-log/`, `health-log/` and `running-metrics-log/` (current volume, recovery and metrics),
  and the current zones and VDOT (`training-plan.md` if any, `.pheidippides/training-zones.yaml`).
  If the athlete already has goal or planning notes, use them to pre-fill and ask to confirm.
- **One step at a time**, in the order below. Propose, explain the why, wait for the answer.
- **Estimates, not promises.** Every target gets an estimated probability and the reasoning
  behind it (current VDOT, age, best past results, available time). Say what is uncertain.
- **The athlete decides.** The coach proposes and argues; goals, races and trade-offs are the
  athlete's choice and are written down with the date they were agreed.

## 1. Priority and long-term goals

- The **priority** from the profile (e.g. health first, performance second), restated as the
  rule that settles every later conflict.
- **Long-term goals** over 2-3 years, as a path of steps: when, what, estimated probability.
- **Open possibilities**: goals that may come but are not chased, with their probability and
  what they would require.
- **Realistic ceilings** for the athlete's age (age grading, VDOT projections, past bests),
  so goals stay ambitious but possible.
- **How to get there**: the levers that move the goals (volume, running days, strength,
  cross-training, weight, sleep), each with a target and a range that suits the priority.
- **The condition for everything**: the health limit that overrides the plan (e.g. a recurring
  injury), and what is done first when it shows up.

## 2. Races

- **Goal races** (run at maximum): 3-4 a year, at least 6-8 weeks apart. Recovery after a goal
  race: 5K 4-5 days, 10K ~7 days, half marathon 2-3 weeks, marathon 4+ weeks.
- **Training races**: replace a planned session and are run at that session's effort (an easy
  10K instead of the long run, a 5K at Tempo). Run at maximum, they become a goal race and cost
  the recovery of one.
- A rhythm the athlete can keep (e.g. about one race a month, one in three run at maximum).
- Seasons to avoid (heat, darkness, work peaks from the profile).
- Build the calendar from the official regional calendars; mark dates estimated from previous
  editions and verify them when the calendars come out.
- Keep a **discarded** list with the reason (too close to a goal race, hilly, too far, trail),
  so the same races aren't proposed again.

## 3. Macrocycles

Split the season so that each macrocycle ends with one goal race and starts from the VDOT of
the last race or test. For each macrocycle:

| Field | Content |
|---|---|
| Name and period | e.g. "Winter: 5K under 30'", first Monday to race day |
| Weeks | build blocks are longer; a block that starts from a fresh base can be short (refinement) |
| Goal race | name, date, distance, target and its probability |
| Training races | which, and which session they replace |
| Peak volume | km/week at the peak, and the long run at the peak |
| Running days | days per week; extra days are easy runs only |
| Focus | the one or two qualities this block develops |
| Readiness test | a session that says, a few weeks before the race, whether the target holds |
| Exit with | what the athlete should have at the end (VDOT, long run, volume, strength) |

Between macrocycles: a **transition** (1 week after a 5K, 2 after a 10K that ends a season,
2-3 after a half marathon, ~3 at the end of the year) or a short recovery week when the next
block continues from the same base.

## 4. Volume path

- From today's volume to the target range, in steps the athlete's history says they can hold:
  weekly volume +10% at most, deload every 3-4 weeks while volume grows.
- New running days come only when the volume needs them, and they are easy runs.
- Quality stays at 2 sessions a week; volume grows only with easy running.
- Strength and cross-training as fixed parts of the week when the athlete wants them.

## 5. Risk windows

From the history and the profile, list the periods when the athlete tends to stop (work peaks,
darkness, heat, illness) and the countermeasure for each: a minimum week agreed in advance,
morning runs, never more than 7 days without running unless health says so, early signals to
watch (resting HR, HRV, sleep, motivation).

## 6. Rules for every plan

Write down the rules all macrocycles follow, agreed with the athlete. At least:

- mesocycle shape by default (e.g. 3+1) and when to shorten it (2+1);
- how training races fit (they replace a session; after one, nothing grows that week);
- daily adaptation to readiness signals (resting HR, HRV, sleep, pain, feelings) and when a
  persistent problem moves the whole plan;
- progression rules (one variable at a time, the pace changes only after a race or a test);
- the health condition that overrides everything.

## 7. Review

- After each goal race: result, VDOT, what it changes in the next macrocycle, updated
  probabilities. Record the review with its date at the top of the plan.
- When a race date changes, move the macrocycle borders, not the structure.
- Only the next macrocycle is written in detail, during the transition before it.

## Season plan template

`season-plan.md` at the repository root, in the athlete's language:

```markdown
# Season Plan YYYY-YYYY
agreed: YYYY-MM-DD · reviewed: YYYY-MM-DD (after <race>)

## Priority
...

## Long-term goals
| When | Goal | Probability | Status |
|---|---|---|---|

Open possibilities: | Goal | Probability | Notes |
Realistic ceilings: ...
How to get there: volume, days, strength, cross-training, weight, sleep
Condition for everything: ...

## Races
Rules: goal races, training races, recovery, months without races
| Date | Race | Type (goal / training) | Notes |
|---|---|---|---|
Discarded: race (reason), ...

## Macrocycles
<timeline: one line per month, macrocycles, transitions and races>

| # | Macrocycle | Period | Weeks | Goal race | Training races | Peak volume | Days |
|---|---|---|---|---|---|---|---|

### M1 · <name>
- Focus, races, volume and long run at the peak, readiness test, exit with

### Transition · <dates>
...

## Risk windows
- <period>: why, countermeasure

## Rules for every plan
1. ...

## Reviews
- YYYY-MM-DD: what changed and why
```
