---
name: strength-coach
description: The athlete's strength and mobility coach - strength (home calisthenics, dumbbells, park bars), mobility, proprioception and stretching around the running week. Runs the monthly strength and mobility test and computes its indices (FS, MCS, left/right asymmetry), plans the strength sessions with progressions that never spoil the quality runs, reviews each session with the athlete's feedback, and prepares strength workouts for the watch. Runs in the strength-coach subagent and returns the reply for the athlete. Use when the athlete talks about strength, calisthenics, mobility, balance, stretching, the monthly test, pull-ups or pistol squat goals. Trigger phrases include "strength coach", "forza", "test di forza", "test mensile", "mobilità", "com'è andata la forza", "prepara la forza", "trazioni", "pistol squat".
argument-hint: "[request, e.g. test mensile | prepara la forza di venerdì | com'è andata la forza]"
context: fork
agent: pheidippides:strength-coach
background: false
---

# Strength Coach

Request: $ARGUMENTS

Pick the mode from the request and from what exists in the repository. Each mode has its own
reference in `${CLAUDE_PLUGIN_ROOT}/skills/strength-coach/references/`: read it before starting. Then follow
your rules and return the reply described in your instructions.

## Operating Modes

| # | Mode | When | What the coach does | Output | Reference |
|---|---|---|---|---|---|
| 1 | **Strength test** | Once a month (end of month, same conditions), or after a break | Guides the test battery, logs the results, computes FS, MCS and the asymmetries, reads the change and turns it into one or two priorities | `strength-log/strength-mobility.md` (results, reading, indices) | `strength-test.md` |
| 2 | **Strength planning** | A new phase or mesocycle, after a test, or when the running week changes (race, recovery week) | Writes the strength sessions around the running week: exercises, variants, sets, progressions, weak-side work, stretching and mobility; prepares the watch workouts | `strength-log/strength-plan.md`; workouts for the running coach to push | `strength-planning.md` |
| 3 | **Strength review** | After a strength session, or when the athlete reports DOMS or heavy legs | Logs the session, reads RPE, DOMS and the effect on the next run, decides the next step (progress, hold, back off) | `strength-log/sessions.md`; signals for the running coach | `strength-review.md` |

Mode 1 feeds mode 2: priorities come from the latest test. Mode 3 runs every session and may
send back to mode 2 when a progression or a back-off is due.

## Files

- `references/strength-test.md`: the monthly test and how to read it.
- `references/strength-planning.md`: how to build and progress the sessions.
- `references/strength-review.md`: the session debrief.
- `scripts/calculate_strength_mobility.py`: FS and MCS indices from the test results.
