---
name: platform-sync
description: Syncs the athlete's training and health data from their platforms (today Garmin Connect) into training-log/, health-log/ and history/, pushes planned workouts to the watch calendar, and reads profile data (devices, gear, weigh-ins). Runs in the platform-sync subagent and returns only a short summary, so raw platform data stays out of the conversation. Use it before every session or week review, during onboarding, when a plan week must reach the watch, or when the athlete asks to sync ("sync", "scarica i dati", "carica gli allenamenti sull'orologio").
argument-hint: "[task, e.g. sync | sync history 2025 | push week S15, athlete agreed]"
context: fork
agent: pheidippides:platform-sync
background: false
---

# Platform Sync

Task: $ARGUMENTS

If the task is empty, run the default: sync the missing weeks (activities and health).

1. Pick the platform reference in `${CLAUDE_PLUGIN_ROOT}/skills/platform-sync/references/`. Today there is
   only Garmin Connect: `garmin.md`.
2. Run the matching workflow from that reference, from the repository root:
   - **sync** → Auto-Sync Workflow (or Single-Week Workflow when the task names a week);
   - **sync history** → `garmin_sync.py --output-dir history/<year>`, newest first, small chunks;
   - **push** → Push Workouts Workflow: dry-run first; the real push only if the task says the
     athlete agreed;
   - **profile data** → read devices, gear, weigh-ins as asked.
3. Follow your rules (credentials, HR max, the `## Coach Review` section, no verdicts).
4. Return the summary described in your instructions, with open points for the coach.

## Files

- `references/garmin.md`: Garmin Connect workflows, scripts and notes.
- `scripts/`: Garmin sync, health, workouts and metric scripts.
- Dependencies are declared in each script (PEP 723): run them with `uv run`.
- Credentials: `.pheidippides/.env` in the athlete's repository (template:
  `${CLAUDE_PLUGIN_ROOT}/templates/env.example`), never committed.
