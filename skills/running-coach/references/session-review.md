# Session Review

A session review reads one run (or race) right after it is done: what was planned, what
happened, how the body answered, and what it means for the next sessions. The athlete gets the
coach's opinion the same day, without waiting for the week review.

Run it after every run or race, when the athlete says it is done or asks how it went.

## How to run it

1. **Sync first.** Run the `pheidippides:platform-sync` skill with the task "sync" (activities with laps
   and health data for the current week). Read only its summary and the updated `training-log/week-N.md`.
   The log's number is the sync numbering (Monday-Sunday), not the plan's week number: match the
   session to the plan by date.
2. **Find the planned session** in `training-plan.md` (same day, same "SXX <type>" name). If the
   athlete ran something else, note it: the review is still on what they did.
3. **Read the context**:
   - **readiness that morning**: resting HR and HRV against their 7-day range, last night's
     sleep, the plantar fascia or other pains at the first steps (the readiness signals in the
     season plan's rules). Nights without the watch don't count for resting HR and HRV;
   - **conditions**: weather (the log's `Meteo` line), terrain, time of day, clothing;
   - **sensor**: chest strap or wrist (wrist HR lags in pace changes; a single spike is asked
     about, never used to raise HR max);
   - **the athlete's own note and RPE** in the log.
4. **Hear the athlete**, one question at a time: how it felt, anything unusual (pain, breathing,
   heavy legs), how they slept. Two or three questions are enough.
5. **Judge on the governing measure** (`training-rules.md`, section 3):
   - **easy runs and long runs**: HR against the ceiling; pace is a consequence. Look at the
     drift (decoupling) on the long run;
   - **Tempo and reps**: pace in the band and consistency between reps (the regularity
     criterion in `training-plan.md`), HR at the end of the reps, recovery between them;
   - **races and tests**: `training-rules.md`, section 5: what the result says about the paces,
     on GPS distance and watch time, with the VDOT from `vdot-tables.md`; compare with earlier races on pace and HR, not on time;
   - **completion**: done, shortened, interrupted or replaced, and why;
   - **strength and cross-training** done that day: one line.
6. **Give the verdict**, short and in plain words:
   - **as expected**: the plan goes on as written;
   - **worse than expected** (higher HR at the same pace, RPE higher than planned, interrupted,
     pain that didn't go away) or **better than expected** (lower HR at the same pace, a
     planned step that felt easy): say what it suggests and whether it is worth adapting. One
     session alone is usually noise; pain, illness or an interrupted session are not. If it is
     worth it, go to Adapt (`adapt.md`).
   - Better than expected never raises the paces by itself: paces change only after a race or
     a test.
7. **Say what comes next**: the next session as planned, or the change proposed.

## Write it down

Under `## Coach Review` at the end of `training-log/week-N.md` (create the heading if missing),
one subsection per session, newest first. The sync keeps this section when it rebuilds the
file; never write coach notes elsewhere in the week file.

```markdown
## Coach Review

### YYYY-MM-DD · SXX <type>
- **Planned:** ...
- **Done:** distance, time, governing measure (HR or pace), reps
- **Context:** readiness (resting HR, HRV, sleep), weather, sensor
- **Athlete:** what they said
- **Verdict:** as expected / worse / better, and why
- **Next:** next session as planned / proposed change (see Adapt)
```

Keep it short (5-8 lines). Notable observations for the N=1 notes go to `teoria/esperimenti.md`.
Then update the dashboards (`dashboard.md`).
