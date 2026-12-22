# Strength Test

The monthly battery of strength, control and mobility tests. The protocol, the results table,
the readings and the indices are all in `strength-log/strength-mobility.md`: that file is the
source, this reference says how to run and read it.

## When

- Once a month, at the end of the month, in the same conditions as the last one: a day without
  running or before an easy run, warm muscles (5' of brisk walking or mobility), about 15'.
- Not in a race week, not with DOMS, not with a pain that changes how a test is done.
- After a break of 3-4 weeks or more, before restarting the strength plan.

## How

1. Read the protocol in `strength-mobility.md` and the notes of the last test (variant used,
   fixed marks, tests to re-check). The athlete repeats each test **exactly as last time**:
   same variant, same mark, same order.
2. Collect the results one test at a time, both sides. Ask only for what is missing.
3. Add the row to the results table, with the notes on variants and anything unusual.
4. Run `uv run ${CLAUDE_PLUGIN_ROOT}/skills/strength-coach/scripts/calculate_strength_mobility.py`: it
   rewrites the `## Indici` section (FS, MCS) read by the monthly profile.
5. Write a short reading under the table (`### Lettura del <date>`): per test right, left,
   previous value, asymmetry, reference, verdict; then the 3-5 points that matter.

## Reading

- **The weak side decides**: the indices count only the weaker side, so they move only when the
  weak side improves.
- **Asymmetry** = (better side − worse side) / better side × 100. Under 10%: fine. 10-15%:
  watch. Over 15%: one extra set on the weak side in the plan.
- **A single odd value is first a test problem** (fatigue, time of day, first attempt): re-check
  it with two attempts before changing the plan.
- **References** are "adequate for a runner", not maxima. When a test sits at the reference
  for two months, the reference may rise (write the change, the date and the reason in the
  file); the script recomputes the history so the trend stays comparable.
- Out of the reading come **one or two priorities** for strength planning (e.g. "calves to 25+",
  "right side plank"), not a list of everything.

## Running posture

Test 8 (video of the trunk lean in the long run, start versus end) is filmed during a run: ask
the running coach to put it in the long run of the test week.
