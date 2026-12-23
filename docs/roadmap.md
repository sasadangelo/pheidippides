---
title: Roadmap
---

# Roadmap

What comes next for Pheidippides. It is a plan, not a promise: each item becomes one or more
releases and moves to the
[changelog](https://github.com/sasadangelo/pheidippides/blob/main/CHANGELOG.md) when it ships.

- [Phase 1: stress](#phase-1-stress)
- [Phase 2: climate](#phase-2-climate)
- [Phase 3: race prediction](#phase-3-race-prediction)
- [Also planned](#also-planned)

## Phase 1: stress

Today the recovery check reads resting HR, HRV, sleep and training load. What happens during the
rest of the day is missing.

- **H1. Daily stress from Garmin.** The health sync downloads each day's stress (average, maximum,
  time at rest and at low, medium and high stress) and Body Battery (charged, drained), and adds
  them to `health-log/daily-health.md` with the 7-day range the other signals have. Days without
  the watch stay N/A.
- **H2. Stress in the coaching.** The recovery check reads the trend with sleep, load and what the
  athlete says, and warns the running coach after several days above the athlete's own range.
  One high day never changes a session. Garmin derives stress from heart rate variability, so it
  isn't counted as independent proof next to a low HRV.
- **H3. Stress on the health dashboard**, next to resting HR, HRV and sleep.

## Phase 2: climate

Today each run is logged with the weather at its start, and a hot day is flagged. Nothing looks
ahead, and the effect of heat on the athlete isn't measured.

- **C1. Forecast for the planned sessions and races.** Temperature, humidity, dew point, wind and
  rain at the place and hour of the run, from a weather service. The usual training place and
  hour become settings in `.pheidippides/config.yml`. For a race too far away for a forecast, the
  typical climate of that place, date and hour from past years, labelled as such.
- **C2. The athlete's own heat response.** How much pace and HR move with temperature and dew
  point, from the athlete's logged runs at comparable effort. Until there are enough warm runs,
  a published adjustment is used and declared as generic.
- **C3. Climate in the coaching.** Week planning and Adapt move or ease a quality session when the
  forecast calls for it, correct the target pace for the heat, and plan the acclimatisation before
  a warm race. The session review separates a hot day from a loss of fitness.

## Phase 3: race prediction

A finish time for one race, on its course and in its weather, not only for a distance. It needs
the climate of phase 2.

- **P1. Base prediction.** The time on a flat course in cool weather, from the athlete's threshold,
  critical speed, endurance and recent races, always as a range. Garmin's own race prediction is
  shown for comparison.
- **P2. The course.** From the race's GPX file, or from the Garmin activity of a past edition:
  - *Elevation:* the cost of each climb and the partial gain of each descent, kilometre by
    kilometre, not just the total ascent.
  - *Curves:* sharp turns and U-turns that break the rhythm, and the extra metres run off the
    ideal line. Their effect on a road race is usually small and GPS tracks are noisy, so they
    get a cautious estimate, and none when the track isn't good enough.
- **P3. The weather.** Temperature, humidity and wind at the hour of the race, with C2's heat
  response. The prediction is refreshed as the forecast gets closer.
- **P4. Prediction into strategy.** The race strategy gets the predicted range, the pace per
  kilometre adjusted for the course, and how much each factor costs (course, weather), so the
  athlete sees why. It never asks for more than the training has shown.
- **P5. Checking itself.** The model is first tested on the athlete's past races; after each new
  race the analysis compares prediction and result, and the error corrects the next one.

## Also planned

- **Dashboards in English**, then in other languages.
- **Other platforms** besides Garmin Connect.
