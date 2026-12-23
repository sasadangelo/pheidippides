# Changelog

## Unreleased

- **Roadmap** ([docs/roadmap.md](docs/roadmap.md)), linked from the README and the site: daily
  stress from Garmin, climate, and race prediction on the real course and weather.
- **Animated scenes** in the README and on the site, as in Montaigne: the hero (a run reviewed,
  the next session adapted and sent to the watch), the install, the onboarding and a week with
  the coach. SVG animated with CSS only, built by `assets/readme/build.py`.

## 0.1.1 — 2026-12-22

- **See it in action** (README and site): links to the athlete's live dashboards instead of
  screenshots, the same four as on the athlete's home and in the same order (the plan week by
  week, the results dashboard, health, nutrition), two per row on the site. The pages are in
  Italian for now.

## 0.1.0 — 2026-12-22

First release as a Claude Code plugin, split from the author's training repository (now
[pheidippides-athlete](https://github.com/sasadangelo/pheidippides-athlete)).

- **Plugin layout**: `.claude-plugin/` (manifest and one-plugin marketplace), `skills/`
  (running-coach, health-coach, strength-coach, platform-sync), `agents/` (their subagents,
  namespaced as `pheidippides:<name>`), `scripts/`, `templates/`, `docs/` (the site).
- **Engine and athlete are separate**: the athlete's settings live in their repository, in
  `.pheidippides/config.yml` (periods, site, bands), `.pheidippides/training-zones.yaml` and
  `.pheidippides/.env`; the scripts find them from the current directory upwards
  (`scripts/pheidippides_athlete.py`). No athlete's value is left in the plugin.
- **The coach's identity** (purpose, communication style, the team, the planning hierarchy, the
  operating rules) moved from the athlete's `CLAUDE.md` into the running-coach skill; the
  onboarding writes a short `CLAUDE.md` that starts every session with it.
- **Scripts run with `uv run`**: dependencies declared inline (PEP 723), no `requirements.txt`.
- **Onboarding sets up the athlete's repository** from `templates/` (config, zones, credentials
  template, `.gitignore`, `CLAUDE.md`).
