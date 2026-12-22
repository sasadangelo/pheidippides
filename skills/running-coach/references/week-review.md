# Week Review

A week review looks at one week as a whole: was it run as planned, how did the body respond,
and is the plan still right for the weeks ahead. It ends with next week confirmed and on the
watch.

Run it at the end of the current week (usually after the long run), or for a week the athlete
chooses.

## How to run it

1. **Pick the week.** The current one by default; otherwise the one the athlete names. The
   `training-log/week-N.md` number is the sync numbering (Monday-Sunday) and can differ from the
   plan's week number: match them by the date range in the log's header.
2. **Make sure the data is there.** If the log is missing or incomplete, run the
   `pheidippides:platform-sync` skill (task "sync") and read only its summary.
3. **Read**:
   - `training-log/week-N.md`, including the session reviews already under `## Coach Review`
     (don't redo them, build on them);
   - the planned week in `training-plan.md` (sessions, volume, phase and focus);
   - `health-log/daily-health.md` for the week: resting HR, HRV and sleep trends;
   - the 2-3 weeks before, for trends.
4. **Hear the athlete first**, one question at a time: the headline of the week, a session that
   stood out, the body (aches, the plantar fascia), recovery and energy, life (work, sleep).
5. **Analyze the week**:
   - **completion**: sessions done, shortened, missed or replaced, and why;
   - **volume**: actual vs planned km, and the long run;
   - **load**: TSS, RPE and sRPE against the previous weeks; the hardest session;
   - **sessions**: a line each from the session reviews, judged on the governing measure
     (`training-rules.md`, section 3);
   - **recovery**: resting HR, HRV and sleep across the week; how many readiness signals were
     out of range, and on which days;
   - **strength and cross-training**: done or not, and whether it disturbed the running;
   - **trends**: compare with blocks at the same stage and prior base, not just the week
     before. One bad week is noise; two or three in a row are a message.
6. **Give the verdict**: **as planned**, **worse than expected** or **better than expected**,
   with the one or two facts behind it. If the plan no longer fits, go to Adapt (`adapt.md`);
   otherwise the plan goes on as written.
7. **Confirm next week**: the planned sessions, checked against the weekly template, the days
   the athlete can train, the weather and any change from Adapt. Make the sketched sessions
   precise (paces, HR, reps) and, after the athlete agrees, run the `pheidippides:platform-sync` skill to
   push them to the Garmin calendar (task "push week SXX, athlete agreed"). Give every session
   a name unique within the week: the watch copies only one of two same-named workouts, so when
   two sessions share a type add the duration or distance (`S17 Easy Run 35'`,
   `S17 Easy Run 40' + Strides`). Alerts and notes follow the watch preferences in
   `athlete-profile.md` (e.g. easy runs without pace alerts, the pace band and the HR ceiling in
   the notes).
8. **Focus for next week**: one or two things, not a list.

## Write it down

- **`training-log/week-N.md`**, under `## Coach Review`, a `### Week review` subsection above
  the session reviews:

  ```markdown
  ### Week review · YYYY-MM-DD
  - **Planned vs done:** sessions, km (planned km), long run
  - **Load and recovery:** TSS, RPE, resting HR / HRV / sleep trend, signals out of range
  - **Athlete:** the headline in their words
  - **Verdict:** as planned / worse / better, and why
  - **Adapt:** none / what changed (see training-plan.md)
  - **Next week:** focus, pushed to Garmin yes/no
  ```

- **`training-plan.md`**: the `**Esito:**` line under that week (km and % of plan, TSS, RPE,
  one line per session), as in the weeks already closed.
- **`athlete-profile.md`**: agreed decisions in the decision log; values that changed (weight,
  zones, shoes' km).
- After the review, update the dashboards (`dashboard.md`).
