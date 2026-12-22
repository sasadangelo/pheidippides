"""pheidippides_athlete.py: find and read the athlete's repository.

Every athlete coached with Pheidippides has a repository of their own (profile, plans, logs,
dashboards) with a `.pheidippides/` folder at its root, written by the onboarding:

    .pheidippides/config.yml           periods, site, links (see templates/config.yml)
    .pheidippides/training-zones.yaml  HR max, resting HR, threshold, power (see templates/)
    .pheidippides/.env                 platform credentials, never committed

The plugin's scripts import this module instead of carrying values of one athlete. The folder
is looked up from the current directory upwards, so the scripts work from anywhere inside the
athlete's repository.

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the plugin's scripts/
    from pheidippides_athlete import athlete_root, load_config

    root = athlete_root()          # the athlete's repository (exits with a message if none)
    config = load_config()         # .pheidippides/config.yml as a dict ({} if missing)
"""

from __future__ import annotations

import sys
from pathlib import Path

ATHLETE_DIR = ".pheidippides"
CONFIG_FILE = "config.yml"
ZONES_FILE = "training-zones.yaml"
ENV_FILE = ".env"


class AthleteError(Exception):
    """The athlete's repository cannot be found or read."""


def find_athlete_root(start: Path | None = None) -> Path | None:
    """The nearest directory, from start (default: the current one) upwards, with a .pheidippides/ folder."""
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / ATHLETE_DIR).is_dir():
            return folder
    return None


def athlete_root(start: Path | None = None) -> Path:
    """The athlete's repository; exits with a clear message when the current directory is not in one."""
    root = find_athlete_root(start)
    if root is None:
        print(
            f"No {ATHLETE_DIR}/ folder here or above: run the scripts from the athlete's repository, "
            "or set it up with the onboarding (/pheidippides:running-coach).",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return root


def athlete_file(name: str, start: Path | None = None) -> Path:
    """A file of the athlete's .pheidippides/ folder (it may not exist)."""
    return athlete_root(start) / ATHLETE_DIR / name


def zones_path(start: Path | None = None) -> Path:
    """The athlete's training-zones.yaml."""
    return athlete_file(ZONES_FILE, start)


def env_path(start: Path | None = None) -> Path:
    """The athlete's credentials file (.pheidippides/.env)."""
    return athlete_file(ENV_FILE, start)


def load_yaml(path: Path) -> dict:
    """A YAML file as a dict; {} if it is missing or empty."""
    if not path.exists():
        return {}
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - the scripts declare pyyaml
        raise AthleteError("PyYAML is needed to read the athlete's settings (pip install pyyaml)") from exc
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_config(start: Path | None = None) -> dict:
    """The athlete's .pheidippides/config.yml as a dict ({} if missing)."""
    return load_yaml(athlete_file(CONFIG_FILE, start))


def get(config: dict, dotted: str, default=None):
    """The value at a dotted path such as "site.repo_url", or default."""
    node = config
    for key in dotted.split("."):
        if not isinstance(node, dict) or key not in node:
            return default
        node = node[key]
    return node


def period_numbers(config: dict) -> list[int]:
    """The numbers of the athlete's periods (macrocycles), oldest first; [1] when none is configured."""
    numbers = [int(entry["number"]) for entry in get(config, "periods", None) or [] if "number" in entry]
    return sorted(numbers) or [1]


def fill_period_links(page: str, config: dict) -> str:
    """Fill the period placeholders of a page template.

    __PERIOD__ becomes the current (last) period's number; <!--__ARCHIVE__--> becomes links to the
    closed periods' dashboards (" · <a href="dashboard-p1.html">Period 1</a>"), empty with one period.
    """
    numbers = period_numbers(config)
    current = numbers[-1]
    archive = "".join(f' · <a href="dashboard-p{n}.html">Period {n}</a>' for n in numbers[:-1])
    return page.replace("__PERIOD__", str(current)).replace("<!--__ARCHIVE__-->", archive)
