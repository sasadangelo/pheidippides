# Training Planning

Training planning writes the next macrocycle in detail: mesocycles, weekly cycles, sessions,
paces and HR. It turns one row of the season plan into a plan the athlete can run week by week.

Run it during the transition before a macrocycle (with the VDOT of the last race or test), or
when no macrocycle is planned. It needs `athlete-profile.md` and `season-plan.md`: if one is
missing, run onboarding or season planning first.

## How to run it

- **Read first**:
  - `athlete-profile.md`: availability (days, maximum time per session, long-run day), sleep,
    health and injuries, strength setting, coaching preferences (progression speed, watch pace
    range, metrics);
  - `season-plan.md`: this macrocycle's row (period, weeks, goal race and target, training
    races, peak volume, running days, focus, readiness test, exit with) and the rules for
    every plan;
  - the history: `history/` (blocks at the same stage and with a similar prior base, recurring
    patterns), the closing macrocycle (`training-plan.md`, `coaching-log/`);
  - the current state: the last 3-4 weeks of `training-log/`, `health-log/` and `running-metrics-log/`, the zones in
    `.pheidippides/training-zones.yaml`;
  - `training-rules.md` (next to this file) for paces, HR, session limits, the weekly structure
    (section 7) and how sessions are written (section 8), and `vdot-tables.md` for the VDOT.
- **Draft, then agree.** Propose the plan one block at a time (steps below), explain the why,
  and wait for the athlete. Mark the plan as a draft until they confirm it.
- **Fit the constraints.** Every session must fit the athlete's time limit for that day; if a
  session doesn't fit, change the session, not the limit.

## 1. Close the previous macrocycle

- Planned vs done: weeks completed, volume, long run and Tempo reached, missed or adapted weeks.
- The goal race: result (watch data), VDOT, how it was run, what it says about the paces.
- What worked and what didn't, in the athlete's words and in the data.
- Archive the old plan in `history/<year>/` before `training-plan.md` is replaced.

## 2. Goal and paces

- The goal race and its target from the season plan, confirmed with the latest VDOT; if the
  VDOT says the target is out of reach, reopen it with the athlete instead of forcing it.
- Paces and HR zones from the last race or test (`training-rules.md`, sections 2 and 5). The pace
  table and the zones live in `training-plan.md` only ("Ritmi e FC di Riferimento"); HR max,
  resting HR, threshold HR and threshold pace in `.pheidippides/training-zones.yaml`. After changing
  the yaml, run `uv run ${CLAUDE_PLUGIN_ROOT}/scripts/calculate_hr_zones.py`.
- The target time never sets the paces: check it for realism against the VDOT (table A1).
- The readiness test and its date (a few weeks before the race), and what happens if it fails.

## 3. Structure

- **Mesocycles**: the default from the season plan (e.g. 3+1); 2+1 when volume grows fast or
  the signals ask for it. Deload weeks: volume -25-30%, quality kept short, long run shorter.
- **Phases** in order, each with its purpose (lengths in "Phases and plan lengths" below):
  - **base**: easy volume and frequency, tissue capacity (tendons, fascia, calves), strides,
    strength habits; the athlete handles the weekly volume and recovers well;
  - **development**: quality grows (threshold first, then VO2max), the long run keeps growing;
  - **specific**: the race's demands (race-pace work, the readiness test), fewer non-essential
    stresses;
  - **taper**: volume down, frequency and short intensity touches kept; no last-minute fitness;
  - the **transition** after the race belongs to the season plan.
- **Training races**: put them where they replace the right session (usually the long run);
  a deload week can't hold one.
- **Calendar**: holidays, office days, family duties and the days that move because of them.

## 4. Weekly cycle

- The weekly template from the profile (which day is what), with rest days and the long-run day.
- Session types and their role (e.g. reps for speed, Tempo for threshold, long run for
  endurance; easy runs when a day is added).
- **Tempo**: a continuous block up to ~20' at threshold pace (Daniels). Beyond that, more minutes
  come from Cruise Intervals (reps of 5-15' with ~1' of jog every 5'), not from slowing down: a
  longer block may ease a few seconds, but always stays in the Tempo band (threshold -8"/+12",
  e.g. 6:10-6:30 at 6:18). Slower than the band is not a Tempo and the Capacity Score doesn't
  count it.
- Strength and cross-training slots, where they don't harm the key sessions; the `strength-coach`
  fills the strength slots in `strength-log/strength-plan.md`.

## 5. Progressions

For each session type, a week-by-week progression from today's level to the peak, following
the season plan's rules:

- one variable at a time per session (reps, distance, recovery, pace), and at most one
  "longest ever" per week, in rotation between session types;
- long run +1 km at most per step, weekly volume +10% at most;
- the pace changes only after a race or a test;
- in the week after a race nothing grows; a step that was hard is repeated before the next;
- session limits from `training-rules.md` (time at Interval pace, threshold volume per session).

Start from the history: what the athlete already handled in a similar block, and how they
reacted to it.

## 6. Write the plan

Write each session as in `training-rules.md`, section 8 (distance-based reps, warm-up → main set
→ cool-down), and compute each week's volume with `scripts/interval_calculator.py` instead of
estimating it. Before finalizing, check every week against the session limits
(`training-rules.md`, section 4) and against the common design errors:

- too much moderate running: easy days not truly easy;
- every long run turned into a test;
- workouts that don't match the race, or stay general until the end;
- hard sessions stacked without recovery between them;
- a taper that is too big, or not real;
- strength and tissue capacity left out, or strength heavy just before key sessions;
- the plan doesn't fit the athlete's life (days, time per session, sleep).

Weeks far ahead can stay as a sketch (session type and main set); they are made precise in the
weekly review, with the latest data, before being pushed to the watch.

## Phases and plan lengths

How long a macrocycle usually is, and how it splits (the athlete's base decides whether all
phases are needed):

| Length | Typical for | Split |
|---|---|---|
| ~6-8 weeks | a block that starts from a fresh base (refinement) | 1-2 re-start, 3-4 build, 1-2 sharpen + taper |
| 10-12 weeks | 5K / 10K; half marathon with a base | base 2-4, development 4-6, specific 2-3, taper 1-2 |
| 12-16 weeks | half marathon; minimum marathon for an experienced runner | base 3-6, development 4-6, specific 3-4, taper 1-2 (marathon 2-3) |
| 16-20 weeks | marathon; a big half-marathon rebuild | base 4-6, development 6-8, specific 4-6, taper 2-3 |

## Distance emphases

What each race needs most, and the workouts that serve it (paces and limits from
`training-rules.md`):

| Race | What limits it | Key workouts | Long run |
|---|---|---|---|
| **5K** | aerobic power, economy at fast pace | VO2max reps of 3-5', 5K-pace reps (400-1000 m), one threshold session, strides | present, easy, moderate length |
| **10K** | threshold, aerobic strength | Cruise Intervals and Tempo continuo (the key driver), 10K-pace reps (1-2 km), some short reps for economy | moderate and steady, sometimes a gentle progression at the end |
| **Half marathon** | holding near-threshold for long, fatigue resistance | longer and broken Tempo (20-50' in total), HM-pace blocks, long run with a steady finish; fueling practice begins | a major lever, longer, with controlled segments in the specific phase |
| **Marathon** | fuel, tissue breakdown, pacing, endurance under fatigue | marathon-pace blocks inside the long run, medium-long runs, a threshold session to keep the ceiling, strides; fueling is a workout | central; several long efforts, never every long run a race |

## Training plan template

`training-plan.md` at the repository root, in the athlete's language:

```markdown
# Training Plan: <goal race> (<date>)
status: draft / agreed YYYY-MM-DD · season plan: season-plan.md (<macrocycle>)

## Goals
- Goal race: name, date, distance, target · training races: ...
- Days: ... · weeks: Monday-Sunday · length: N weeks
- Readiness test: session, date, criterion

## Context
- Where the athlete starts (last race, VDOT, volume, long run) and why the plan is built this way

## Paces and HR
| Session | Pace | Notes |
|---|---|---|
HR zones: | Zone | HR | Use |

## Structure
| Mesocycle | Weeks | Phase | Focus |
|---|---|---|---|

## Week by week
### Week 1 (dates) · <phase>
**Volume**: 00 km
- **<Session>**: warm-up, main set @ pace (recovery), cool-down — km, ~min
**Outcome:** filled in after the week

## Strength
- Pointer to `strength-log/strength-plan.md` (written by the strength coach)
```
