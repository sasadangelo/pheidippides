---
title: Development
---

# Developing Pheidippides

How the plugin is built, how to work on it, and how to extend it.

- [1. The repository](#1-the-repository)
- [2. Design principles](#2-design-principles)
- [3. Working on the plugin (edit mode)](#3-working-on-the-plugin-edit-mode)
- [4. Writing a skill](#4-writing-a-skill)
- [5. Scripts](#5-scripts)
- [6. Adding a platform](#6-adding-a-platform)
- [7. Testing](#7-testing)
- [8. Releasing](#8-releasing)

## 1. The repository

```
pheidippides/
├── .claude-plugin/
│   ├── plugin.json            # plugin manifest
│   ├── marketplace.json       # one-plugin marketplace
│   └── icon.png
├── skills/
│   ├── running-coach/         # the main coach: identity, rules, 8 modes (references/), pace scripts
│   ├── health-coach/          # recovery, sleep, nutrition, pain (runs in its subagent)
│   ├── strength-coach/        # test, planning, review (runs in its subagent)
│   └── platform-sync/         # Garmin Connect: sync, health, workouts, metric scripts
├── agents/                    # the subagents: health-coach, strength-coach, platform-sync
├── scripts/
│   ├── pheidippides_athlete.py   # shared: finds and reads the athlete's repository
│   ├── calculate_hr_zones.py, calculate_training_load.py
│   ├── build_plan_page.py, build_progress.py, build_health_pages.py   # the dashboards
│   └── *_template.html        # the pages' templates
├── templates/                 # what the onboarding copies into an athlete's repository
│   ├── config.yml, training-zones.yaml, env.example, gitignore, CLAUDE.md
├── assets/readme/
│   ├── build.py               # writes the animated scenes to docs/assets/
│   └── src/pheidippides.webp  # the portrait the hero scene inlines
└── docs/                      # this site (GitHub Pages); docs/assets/ holds the scenes
```

The README and the site show four animated scenes (`hero`, `install`, `onboarding`, `week`):
SVG files animated with CSS only, so GitHub shows them as plain images. Don't edit them by hand:
change `assets/readme/build.py` and run `python3 assets/readme/build.py`. The install scene reads
the version and the number of coaches, agents and scripts from the plugin, so rebuild it at every
release.

Every component is namespaced by the plugin's name: the skills are `/pheidippides:running-coach`
and so on, and the subagents are `pheidippides:health-coach`, `pheidippides:strength-coach` and
`pheidippides:platform-sync` (the `agent:` field of the forked skills).

## 2. Design principles

1. **Engine and athlete are separate.** The plugin holds no value of one athlete: no name, HR, pace,
   race, place or date. Everything athlete-specific is in the athlete's repository: the profile,
   the plans and logs, and `.pheidippides/` (`config.yml`, `training-zones.yaml`, `.env`), read at
   run time. A new setting gets a field in `templates/config.yml`, with a comment and a default.
2. **Health first.** No skill pushes through pain, illness or bad recovery signals; the health
   coach never diagnoses or prescribes.
3. **Raw data stay out of the conversation.** Platform calls, health and strength run in their
   subagents and return a short summary.
4. **The athlete decides.** Workouts reach the watch only after the athlete agrees; HR max changes
   only with their confirmation; commits and pushes only when they ask.
5. **Methods are references, N=1 data decide.** Rules live in
   `skills/running-coach/references/training-rules.md`, in English; the athlete's own decisions
   live in their profile's decision log.
6. **Small, targeted edits to the athlete's files.** The `## Coach Review` section belongs to the
   coach and the sync keeps it.

## 3. Working on the plugin (edit mode)

Install the plugin from your clone, so edits take effect without reinstalling:

```shell
# once: add the clone as a local marketplace
claude plugin marketplace add /path/to/pheidippides

# in the athlete's repository: install it for that project
cd /path/to/your-training
claude plugin install pheidippides@pheidippides --scope project
```

A plugin listed by a relative path (`"source": "./"`) in a marketplace added from a local path
loads in place: Claude Code reads the files in your clone. After an edit, run `/reload-plugins`
(or start a new session). To let the scripts read the clone without prompts, add it to
`permissions.additionalDirectories` in the athlete's `.claude/settings.local.json`.

For a quick test without installing: `claude --plugin-dir /path/to/pheidippides`.

## 4. Writing a skill

A skill is a folder `skills/<name>/` with a `SKILL.md` (front matter `name`, `description`; for a
skill that runs in a subagent, `context: fork` and `agent: pheidippides:<agent>`).

- The description says precisely when to use the skill, with trigger phrases.
- Paths to plugin files start with `${CLAUDE_PLUGIN_ROOT}/`: Claude Code substitutes it in skill
  and agent content (not in the environment of Bash commands). References use the same notation.
- Paths to the athlete's files are relative to the athlete's repository root.
- Long material goes in `references/`, read only when needed.
- Add the skill to the README and to this site.

## 5. Scripts

Scripts are Python files with their dependencies declared inline (PEP 723), run with `uv run`
from the athlete's repository root:

```python
#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
```

```shell
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/build_plan_page.py
```

Scripts that need the athlete's settings import the shared module:

```python
sys.path.insert(0, str(Path(__file__).resolve().parent))   # the plugin's scripts/
from pheidippides_athlete import athlete_root, get, load_config, zones_path

root = athlete_root()                   # finds .pheidippides/ from the current directory up
config = load_config()                  # .pheidippides/config.yml as a dict
get(config, "site.repo_url", "")        # any value by dotted path
zones_path()                            # .pheidippides/training-zones.yaml
```

Page templates use `__PERIOD__` (the current period's number) and `<!--__ARCHIVE__-->` (links to
the closed periods), filled by `fill_period_links()`. The Garmin scripts read the credentials
from `.pheidippides/.env`.

## 6. Adding a platform

1. Write `skills/platform-sync/references/<platform>.md` with the same workflows as `garmin.md`:
   setup, auto-sync, single week, push workouts.
2. Write its scripts so they produce the same files: `training-log/week-N.md` (same fields and lap
   table), `health-log/daily-health.md`.
3. Teach the onboarding (section 3) to connect it, and `platform-sync/SKILL.md` to pick it.

## 7. Testing

- `claude plugin validate .` checks the manifests and paths.
- **Regression on a real repository**: run the page builders from an athlete's repository and
  compare with the committed pages; only the generation date may change.

  ```shell
  cd /path/to/your-training
  uv run /path/to/pheidippides/scripts/build_plan_page.py
  uv run /path/to/pheidippides/scripts/build_progress.py
  uv run /path/to/pheidippides/scripts/build_health_pages.py
  git diff --stat docs
  ```

- Skills: run them on a test repository, and on a folder without `.pheidippides/` to check that
  the coach sends you to the onboarding.

## 8. Releasing

1. Update `CHANGELOG.md`.
2. Bump `version` in `.claude-plugin/plugin.json`: users on a GitHub install stay on the cached
   version until it changes.
   Then rebuild the scenes (`python3 assets/readme/build.py`): the install scene shows the version.
3. Commit, tag (`vX.Y.Z`) and push.
