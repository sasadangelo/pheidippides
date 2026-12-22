"""
build.py — build the animated scenes of the README and of the site.

The scenes are SVG files animated with CSS only, so GitHub shows them as plain images and they
play by themselves. An SVG shown as an image cannot load other files: the Pheidippides portrait
(src/pheidippides.webp) is inlined as a data URI.

Each scene has a timeline in seconds. Every animated element is hidden at the start of the
loop, appears at its moment, and stays until the whole scene fades out and starts again. With
"reduce motion" set, or without CSS animation, a scene shows its last frame, complete.

The scenes are written to docs/assets/, which both the README and the Pheidippides site (served
by GitHub Pages from docs/ only) show. The engine is the one of Montaigne's README scenes.

  python3 assets/readme/build.py        # writes hero.svg, install.svg, onboarding.svg and week.svg
"""

import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PORTRAIT = HERE / "src" / "pheidippides.webp"
OUT = ROOT / "docs" / "assets"
# The version the install scene shows, from the plugin manifest.
VERSION = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
# The coaches in the order the README presents them.
ORDER = ["running-coach", "health-coach", "strength-coach", "platform-sync"]
SKILLS = sorted((p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")), key=lambda s: (s not in ORDER, ORDER.index(s) if s in ORDER else 0, s))
AGENTS = sorted(p.stem for p in (ROOT / "agents").glob("*.md"))
SCRIPTS = sorted(
    p for p in [*(ROOT / "scripts").glob("*.py"), *(ROOT / "skills").glob("*/scripts/*.py")]
    if p.name != "pheidippides_athlete.py"
)
NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}

WIDTH, HEIGHT = 1200, 420

# The palette of the Pheidippides site (docs/style.css).
PAPER = "#f8f3e7"
LANE = "#f1e9d6"
CARD = "#fffdf7"
BORDER = "#e6dcc6"
TEXT = "#1d1a16"
MUTED = "#6a5f52"
NAVY = "#1b2a52"
GOLD = "#b8892a"
GOLD_LIGHT = "#e3c46a"
GOLD_DARK = "#8a6a1f"
OFF = "#d8cfbd"
GREEN = "#4f9a5a"
AMBER = "#d9a21b"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

BASE_CSS = (
    f".sans{{font-family:{SANS}}}.serif{{font-family:{SERIF}}}.mono{{font-family:{MONO}}}"
    ".grow{transform-box:fill-box;transform-origin:0 50%}"
    ".rise{transform-box:fill-box;transform-origin:50% 100%}"
    ".pop{transform-box:fill-box;transform-origin:50% 50%}"
    "@keyframes blink{0%{opacity:1}50%{opacity:0}}"
    ".blink{animation:blink 1s steps(1) infinite}"
)

Frame = tuple[float, str] | tuple[float, str, str]


class Timeline:
    """
    The CSS animations of one scene, on a loop of `length` seconds.

    Args:
        length: Seconds of one loop
        fade: Seconds at which the scene starts to fade out before the loop starts again
    """

    def __init__(self, length: float, fade: float) -> None:
        self.length = length
        self.fade = fade
        self.gone = fade + 0.7
        self._rules: list[str] = []

    def _pct(self, t: float) -> str:
        return f"{t / self.length * 100:.3f}%"

    def frames(self, name: str, frames: list[Frame]) -> str:
        """
        Add an animation made of keyframes and return the class that runs it.

        Args:
            name: Name of the animation and of its class
            frames: (seconds, css) or (seconds, css, timing function of the segment that starts there)

        Returns:
            The class name, to put on the element
        """
        steps = []
        for frame in frames:
            t, css = frame[0], frame[1]
            timing = f"animation-timing-function:{frame[2]};" if len(frame) == 3 else ""
            steps.append(f"{self._pct(t)}{{{css};{timing}}}")
        self._rules.append(f"@keyframes {name}{{{''.join(steps)}}}")
        self._rules.append(f".{name}{{animation:{name} {self.length}s linear infinite}}")
        return name

    def show(
        self,
        name: str,
        at: float,
        hidden: str = "opacity:0",
        shown: str = "opacity:1",
        lasts: float = 0.35,
        until: float | None = None,
        timing: str = "ease-out",
    ) -> str:
        """
        Add an element that goes from `hidden` to `shown` at `at` seconds.

        Args:
            name: Name of the animation and of its class
            at: Seconds at which it starts to appear
            hidden: CSS of the hidden state
            shown: CSS of the shown state
            lasts: Seconds the appearance takes
            until: Seconds at which it disappears again; by default it stays until the scene fades out.
                An element that disappears is hidden in the still last frame too.
            timing: Timing function of the appearance

        Returns:
            The class name, to put on the element
        """
        frames: list[Frame] = [(0, hidden), (at, hidden, timing), (at + lasts, shown)]
        if until is not None:
            frames += [(until, shown), (until + 0.3, hidden), (self.length, hidden)]
            self._rules.append(f".{name}{{{hidden}}}")
        else:
            frames += [(self.gone, shown), (self.gone + 0.01, hidden), (self.length, hidden)]
        return self.frames(name, frames)

    def grow(self, name: str, start: float, end: float, timing: str = "linear", axis: str = "X") -> str:
        """
        Add an element that grows between `start` and `end`: from its left edge (put it with the class
        "grow") or, with axis "Y", from its bottom edge (class "rise").

        Returns:
            The class name, to put on the element
        """
        zero, one = f"transform:scale{axis}(0)", f"transform:scale{axis}(1)"
        return self.frames(
            name,
            [
                (0, zero),
                (start, zero, timing),
                (end, one),
                (self.gone, one),
                (self.gone + 0.01, zero),
                (self.length, zero),
            ],
        )

    def fade_out(self, name: str) -> str:
        """Add the fade of the whole scene at the end of the loop, and return its class."""
        return self.frames(
            name,
            [
                (0, "opacity:1"),
                (self.fade, "opacity:1"),
                (self.gone, "opacity:0"),
                (self.length - 0.2, "opacity:0"),
                (self.length, "opacity:1"),
            ],
        )

    def css(self) -> str:
        """Return the CSS of every animation added."""
        return "".join(self._rules)


def svg_document(label: str, css: str, body: str) -> str:
    """
    Wrap a scene in an SVG document with the paper background.

    Args:
        label: What the scene shows, for screen readers
        css: The scene's CSS
        body: The scene's elements

    Returns:
        The SVG document
    """
    reduced = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.blink{display:none}}"
    background = (
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="18" fill="{PAPER}" stroke="{BORDER}" '
        f'stroke-width="2"/><rect x="9" y="9" width="{WIDTH - 18}" height="{HEIGHT - 18}" rx="12" fill="none" '
        f'stroke="{GOLD}" stroke-opacity=".35"/>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" '
        f'role="img" aria-label="{label}"><title>{label}</title><style>{BASE_CSS}{css}{reduced}</style>'
        f"{background}{body}</svg>\n"
    )


def portrait_uri() -> str:
    """Return the Pheidippides portrait as a data URI."""
    return "data:image/webp;base64," + base64.b64encode(PORTRAIT.read_bytes()).decode("ascii")


def terminal(tl: Timeline, command: str, x: int, width: int, typed: tuple[float, float]) -> list[str]:
    """
    A terminal at the top of a scene where a command is typed.

    Args:
        tl: The scene's timeline
        command: The command typed
        x: Left edge of the terminal
        width: Width of the terminal
        typed: Seconds at which the typing starts and ends

    Returns:
        The terminal's elements
    """
    start, end = typed
    typed_width = 13 * len(command)
    steps = f"steps({len(command)},end)"
    clip = tl.grow("type", start, end, timing=steps)
    moved = f"transform:translateX({typed_width}px)"
    cursor = tl.frames(
        "cursor",
        [
            (0, "transform:translateX(0)"),
            (start, "transform:translateX(0)", steps),
            (end, moved),
            (tl.gone, moved),
            (tl.gone + 0.01, "transform:translateX(0)"),
            (tl.length, "transform:translateX(0)"),
        ],
    )
    return [
        f'<clipPath id="typing"><rect class="grow {clip}" x="{x + 46}" y="48" width="{typed_width}" height="36"/>'
        f"</clipPath>",
        f'<rect x="{x}" y="36" width="{width}" height="58" rx="10" fill="{NAVY}"/>',
        f'<text class="mono" x="{x + 20}" y="72" font-size="20" fill="{GOLD_LIGHT}">❯</text>',
        f'<text class="mono" x="{x + 46}" y="72" font-size="20" fill="{PAPER}" textLength="{typed_width}" '
        f'lengthAdjust="spacingAndGlyphs" clip-path="url(#typing)">{command}</text>',
        f'<g class="blink"><rect class="{cursor}" x="{x + 47}" y="56" width="10" height="22" fill="{GOLD_LIGHT}"/></g>',
    ]


def terminal_result(cls: str, text: str, right: int) -> str:
    """A result shown at the right end of the terminal."""
    return (
        f'<text class="sans {cls}" x="{right}" y="71" font-size="16" font-weight="600" text-anchor="end" '
        f'fill="{GOLD_LIGHT}">{text}</text>'
    )


def typed_line(
    tl: Timeline, name: str, text: str, x: int, y: int, typed: tuple[float, float], keep_cursor: bool = False
) -> list[str]:
    """
    A line typed after a prompt, in a terminal of several lines.

    Args:
        tl: The scene's timeline
        name: Prefix of the line's animations
        text: The text typed
        x: Left edge of the prompt
        y: Baseline of the line
        typed: Seconds at which the typing starts and ends
        keep_cursor: Whether the cursor stays, blinking, after the line is typed

    Returns:
        The line's elements
    """
    start, end = typed
    width = round(10.2 * len(text))
    steps = f"steps({len(text)},end)"
    clip = tl.grow(f"{name}type", start, end, timing=steps)
    moved = f"transform:translateX({width}px)"
    after = 1 if keep_cursor else 0
    cursor = tl.frames(
        f"{name}cursor",
        [
            (0, "opacity:0;transform:translateX(0)"),
            (start - 0.3, "opacity:0;transform:translateX(0)"),
            (start - 0.29, "opacity:1;transform:translateX(0)"),
            (start, "opacity:1;transform:translateX(0)", steps),
            (end, f"opacity:1;{moved}"),
            (end + 0.3, f"opacity:{after};{moved}"),
            (tl.gone, f"opacity:{after};{moved}"),
            (tl.gone + 0.01, "opacity:0;transform:translateX(0)"),
            (tl.length, "opacity:0;transform:translateX(0)"),
        ],
    )
    prompt = tl.show(f"{name}prompt", start - 0.3, lasts=0.01)
    text_x = x + 24
    return [
        f'<clipPath id="{name}clip"><rect class="grow {clip}" x="{text_x}" y="{y - 18}" width="{width}" height="24"/>'
        f"</clipPath>",
        f'<text class="mono {prompt}" x="{x}" y="{y}" font-size="17" fill="{GOLD_LIGHT}">❯</text>',
        f'<text class="mono" x="{text_x}" y="{y}" font-size="17" fill="{PAPER}" textLength="{width}" '
        f'lengthAdjust="spacingAndGlyphs" clip-path="url(#{name}clip)">{text}</text>',
        f'<g class="blink"><rect class="{cursor}" x="{text_x + 1}" y="{y - 15}" width="9" height="19" '
        f'fill="{GOLD_LIGHT}"/></g>',
    ]


def small_label(x: float, y: float, text: str, anchor: str = "start", color: str = MUTED) -> str:
    """A small capitalised label."""
    return (
        f'<text class="sans" x="{x}" y="{y}" font-size="12" font-weight="700" letter-spacing="1.5" '
        f'text-anchor="{anchor}" fill="{color}">{text}</text>'
    )


def watch(cx: float, cy: float, r: float, text: str) -> str:
    """A round sports watch with a workout name on its face."""
    return (
        f'<rect x="{cx - r * 0.55}" y="{cy - r * 1.55}" width="{r * 1.1}" height="{r * 3.1}" rx="{r * 0.3}" '
        f'fill="{MUTED}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{NAVY}" stroke="{GOLD}" stroke-width="2.5"/>'
        f'<text class="sans" x="{cx}" y="{cy + 4}" font-size="{r * 0.36:.1f}" font-weight="700" text-anchor="middle" '
        f'fill="{GOLD_LIGHT}">{text}</text>'
    )


def hero() -> str:
    """
    The hero: a run reviewed with the athlete, the next session adapted and sent to the watch, the
    dashboard rebuilt.

    Returns:
        The SVG document
    """
    tl = Timeline(length=16.0, fade=14.8)
    css = [
        "@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}",
        ".float{animation:float 6s ease-in-out infinite}",
    ]
    portrait = f'<g class="float"><image href="{portrait_uri()}" x="14" y="14" width="392" height="392"/></g>'

    scene = terminal(tl, "/pheidippides:running-coach how did it go?", 430, 740, (0.4, 2.4))
    scene.append(terminal_result(tl.show("synced", 2.7), "✓ synced", 1152))

    # The loop of a session: each stage lights up in turn.
    stages = [("sync", 2.7), ("review", 4.6), ("ask", 6.3), ("adapt", 8.4), ("watch", 9.8), ("dashboard", 11.0)]
    for i, (stage, at) in enumerate(stages):
        x = 430 + i * 125
        lit = tl.show(f"stage{i}", at, lasts=0.25)
        scene.append(f'<rect x="{x}" y="110" width="115" height="34" rx="17" fill="{CARD}" stroke="{BORDER}"/>')
        scene.append(
            f'<text class="sans" x="{x + 57.5}" y="132" font-size="15" text-anchor="middle" fill="{MUTED}">{stage}</text>'
        )
        scene.append(
            f'<g class="{lit}"><rect x="{x}" y="110" width="115" height="34" rx="17" fill="{NAVY}"/>'
            f'<text class="sans" x="{x + 57.5}" y="132" font-size="15" font-weight="600" text-anchor="middle" '
            f'fill="{GOLD_LIGHT}">{stage}</text></g>'
        )

    # sync: the run, lap by lap.
    card = tl.show("run", 2.8, hidden="opacity:0;transform:translateY(8px)", shown="opacity:1;transform:translateY(0)")
    scene.append(
        f'<g class="{card}"><rect x="430" y="160" width="380" height="240" rx="12" fill="{CARD}" stroke="{BORDER}" '
        f'stroke-width="1.5"/>{small_label(450, 184, "TUESDAY · TEMPO")}'
        f'<text class="serif" x="450" y="212" font-size="22" font-weight="700" fill="{NAVY}">3.0 km · 6:19 /km</text>'
        f'<text class="sans" x="790" y="212" font-size="13" text-anchor="end" fill="{MUTED}">band 6:05-6:25</text></g>'
    )
    laps = [("km 1", "6:15", "HR 156", 200, NAVY), ("km 2", "6:18", "HR 159", 196, NAVY), ("km 3", "6:24", "HR 163", 188, GOLD)]
    for i, (km, pace, hr, width, color) in enumerate(laps):
        y = 226 + i * 28
        bar = tl.grow(f"lap{i}", 3.1 + i * 0.4, 3.45 + i * 0.4, timing="ease-out")
        value = tl.show(f"lapv{i}", 3.4 + i * 0.4, lasts=0.2)
        scene.append(
            f'<text class="sans {value}" x="450" y="{y + 15}" font-size="13" fill="{MUTED}">{km}</text>'
            f'<rect class="grow {bar}" x="495" y="{y + 3}" width="{width}" height="16" rx="8" fill="{color}"/>'
            f'<text class="mono {value}" x="{505 + width}" y="{y + 16}" font-size="13" fill="{TEXT}">{pace}</text>'
            f'<text class="mono {value}" x="790" y="{y + 16}" font-size="13" text-anchor="end" fill="{MUTED}">{hr}</text>'
        )

    # review: the run read against the plan.
    checks = [
        ("✓", GOLD, "every km inside the Tempo band"),
        ("✓", GOLD, "HR under the threshold"),
        ("•", AMBER, "last km slower: fatigue, not a problem"),
    ]
    for i, (mark, color, text) in enumerate(checks):
        cls = tl.show(f"check{i}", 4.8 + i * 0.45, lasts=0.2)
        scene.append(
            f'<text class="sans {cls}" x="450" y="{325 + i * 24}" font-size="14" fill="{TEXT}">'
            f'<tspan fill="{color}" font-weight="700">{mark}</tspan> {text}</text>'
        )

    # ask: one question, and the athlete's answer.
    question = tl.show("question", 6.4, hidden="opacity:0;transform:translateX(-12px)", shown="opacity:1;transform:translateX(0)")
    answer = tl.show("answer", 7.4, hidden="opacity:0;transform:translateX(12px)", shown="opacity:1;transform:translateX(0)")
    scene.append(
        f'<g class="{question}"><rect x="830" y="160" width="250" height="32" rx="16" fill="{NAVY}"/>'
        f'<text class="sans" x="848" y="181" font-size="14" fill="{PAPER}">How did the last km feel?</text></g>'
        f'<g class="{answer}"><rect x="950" y="200" width="220" height="32" rx="16" fill="{CARD}" stroke="{BORDER}"/>'
        f'<text class="sans" x="1156" y="221" font-size="14" text-anchor="end" fill="{TEXT}">Heavy legs, breathing fine</text></g>'
    )

    # adapt: the next session, one step further.
    nxt = tl.show("next", 8.5, hidden="opacity:0;transform:scale(.92)", shown="opacity:1;transform:scale(1)")
    plus = tl.show("plus", 9.1)
    scene.append(
        f'<g class="pop {nxt}"><rect x="830" y="244" width="340" height="66" rx="12" fill="{CARD}" stroke="{GOLD}" '
        f'stroke-width="1.5"/>{small_label(848, 266, "NEXT · THURSDAY")}'
        f'<text class="sans" x="848" y="294" font-size="17" font-weight="700" fill="{NAVY}">Tempo 3.5 km @ 6:15-6:20</text></g>'
        f'<text class="sans {plus}" x="1152" y="266" font-size="12.5" font-weight="700" text-anchor="end" '
        f'fill="{GOLD_DARK}">+500 m, same pace</text>'
    )

    # watch: the workout on the watch calendar.
    on_watch = tl.show("watch", 9.9, hidden="opacity:0;transform:translateY(10px)", shown="opacity:1;transform:translateY(0)")
    scene.append(
        f'<g class="{on_watch}"><rect x="830" y="322" width="165" height="78" rx="12" fill="{CARD}" stroke="{BORDER}" '
        f'stroke-width="1.5"/>{watch(866, 361, 22, "TEMPO")}'
        f'<text class="sans" x="900" y="355" font-size="15" font-weight="700" fill="{NAVY}">Garmin</text>'
        f'<text class="sans" x="900" y="375" font-size="12.5" fill="{GOLD_DARK}">✓ on the watch</text></g>'
    )

    # dashboard: the week's bars, rebuilt.
    board = tl.show("board", 11.1, hidden="opacity:0;transform:translateY(10px)", shown="opacity:1;transform:translateY(0)")
    scene.append(
        f'<g class="{board}"><rect x="1005" y="322" width="165" height="78" rx="12" fill="{CARD}" stroke="{BORDER}" '
        f'stroke-width="1.5"/>'
        f'<text class="sans" x="1074" y="355" font-size="15" font-weight="700" fill="{NAVY}">Dashboard</text>'
        f'<text class="sans" x="1074" y="375" font-size="12.5" fill="{GOLD_DARK}">✓ updated</text></g>'
    )
    for i, height in enumerate([16, 22, 19, 28, 34]):
        bar = tl.grow(f"week{i}", 11.4 + i * 0.15, 11.7 + i * 0.15, timing="ease-out", axis="Y")
        color = GOLD if i == 4 else NAVY
        scene.append(
            f'<rect class="rise {bar}" x="{1019 + i * 10}" y="{386 - height}" width="7" height="{height}" rx="2" '
            f'fill="{color}"/>'
        )

    label = (
        "Pheidippides, the AI running coach for Claude Code: you type /pheidippides:running-coach how did it go? "
        "and the run is synced from Garmin; the coach reads the Tempo lap by lap, 6:15, 6:18 and 6:24 per km, "
        "checks it against the plan, asks how the last kilometre felt, hears 'heavy legs, breathing fine', "
        "adapts Thursday's Tempo to 3.5 km at the same pace, sends it to the watch and updates the dashboard."
    )
    body = portrait + f'<g class="{tl.fade_out("scene")}">{"".join(scene)}</g>'
    return svg_document(label, "".join(css) + tl.css(), body)


def install() -> str:
    """
    The install: the two commands in a terminal, and the coaches they bring.

    Returns:
        The SVG document
    """
    tl = Timeline(length=12.0, fade=10.6)
    static = [
        f'<rect x="40" y="36" width="630" height="360" rx="12" fill="{NAVY}"/>',
        f'<circle cx="64" cy="58" r="6" fill="#e0685a"/><circle cx="84" cy="58" r="6" fill="{GOLD_LIGHT}"/>'
        f'<circle cx="104" cy="58" r="6" fill="#7fb77e"/>',
        f'<text class="mono" x="355" y="63" font-size="13" text-anchor="middle" fill="{MUTED}">claude</text>',
        small_label(710, 62, "WHAT YOU GET"),
    ]
    scene: list[str] = []

    def output(name: str, at: float, y: int, text: str, color: str = GOLD_LIGHT) -> str:
        cls = tl.show(name, at, lasts=0.2)
        return f'<text class="mono {cls}" x="64" y="{y}" font-size="15" fill="{color}">{text}</text>'

    scene += typed_line(tl, "add", "claude plugin marketplace add sasadangelo/pheidippides", 56, 106, (0.4, 2.0))
    scene.append(output("added", 2.3, 136, "✓ Marketplace pheidippides added"))
    scene += typed_line(tl, "inst", "claude plugin install pheidippides@pheidippides", 56, 186, (2.9, 4.3))
    scene.append(output("installed", 4.6, 216, f"✓ Installed pheidippides {VERSION}"))
    contents = f"  {len(SKILLS)} coaches · {len(AGENTS)} agents · {len(SCRIPTS)} scripts"
    scene.append(output("contents", 4.8, 242, contents, "#a9a08f"))
    scene += typed_line(tl, "first", "/pheidippides:running-coach let's start", 56, 300, (7.4, 8.6), keep_cursor=True)
    scene.append(output("next", 8.9, 330, "→ gets to know you, then plans your season"))

    # What the plugin brings: the four coaches, then their agents and the scripts.
    coaches = {
        "running-coach": ("plans the season, reviews", "every run, adapts the plan"),
        "health-coach": ("recovery, pains with a", "traffic light, nutrition"),
        "strength-coach": ("a monthly test and the", "strength sessions"),
        "platform-sync": ("Garmin in, workouts out", "to the watch"),
    }
    for i, skill in enumerate(SKILLS):
        x = 710 + (i % 2) * 230
        y = 76 + (i // 2) * 98
        first, second = coaches.get(skill, ("", ""))
        cls = tl.show(
            f"coach{i}",
            4.9 + i * 0.3,
            hidden="opacity:0;transform:scale(.7)",
            shown="opacity:1;transform:scale(1)",
            lasts=0.3,
        )
        scene.append(
            f'<g class="pop {cls}"><rect x="{x}" y="{y}" width="220" height="88" rx="12" fill="{CARD}" '
            f'stroke="{BORDER}" stroke-width="1.5"/><circle cx="{x + 20}" cy="{y + 25}" r="5" fill="{GOLD}"/>'
            f'<text class="mono" x="{x + 34}" y="{y + 30}" font-size="14" font-weight="700" fill="{NAVY}">{skill}</text>'
            f'<text class="sans" x="{x + 18}" y="{y + 56}" font-size="12.5" fill="{MUTED}">{first}</text>'
            f'<text class="sans" x="{x + 18}" y="{y + 74}" font-size="12.5" fill="{MUTED}">{second}</text></g>'
        )
    extras = [
        ("agents", " · ".join(AGENTS)),
        ("scripts", "sync · metrics · zones · dashboards"),
    ]
    for i, (kind, what) in enumerate(extras):
        y = 286 + i * 40
        cls = tl.show(
            f"extra{i}",
            6.4 + i * 0.3,
            hidden="opacity:0;transform:translateY(8px)",
            shown="opacity:1;transform:translateY(0)",
        )
        scene.append(
            f'<g class="{cls}"><rect x="710" y="{y}" width="450" height="30" rx="15" fill="{PAPER}" stroke="{GOLD}"/>'
            f'<text class="sans" x="728" y="{y + 20}" font-size="13" font-weight="700" fill="{GOLD_DARK}">{kind}</text>'
            f'<text class="mono" x="800" y="{y + 20}" font-size="12.5" fill="{NAVY}">{what}</text></g>'
        )

    label = (
        "Installing Pheidippides in Claude Code: you type claude plugin marketplace add sasadangelo/pheidippides, "
        f"then claude plugin install pheidippides@pheidippides; the {NUMBERS[len(SKILLS)]} coaches appear, "
        f"{', '.join(SKILLS)}, with their {NUMBERS[len(AGENTS)]} agents and the scripts for sync, metrics, zones "
        "and dashboards, and the first command is /pheidippides:running-coach let's start, which gets to know you "
        "and then plans your season."
    )
    body = "".join(static) + f'<g class="{tl.fade_out("scene")}">{"".join(scene)}</g>'
    return svg_document(label, tl.css(), body)


def onboarding() -> str:
    """
    The onboarding: the repository is set up, the profile is built one section at a time, and the
    coach writes what it learned.

    Returns:
        The SVG document
    """
    tl = Timeline(length=14.0, fade=12.6)
    static = [
        small_label(40, 124, "THE PROFILE, ONE SECTION AT A TIME"),
        small_label(420, 124, "WHAT THE COACH LEARNS"),
        small_label(800, 124, "WHAT IT WRITES"),
    ]
    scene = terminal(tl, "/pheidippides:running-coach let's start", 40, 1120, (0.3, 1.6))
    scene.append(terminal_result(tl.show("done", 11.2), "✓ profile written · last 4 weeks synced", 1140))

    # The sections, asked one at a time.
    static.append(
        f'<rect x="40" y="134" width="340" height="262" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1.5"/>'
    )
    sections = [
        "personal data",
        "body measurements",
        "devices and platforms",
        "first sync",
        "gear",
        "running history",
        "goals",
        "availability and life",
        "health",
        "strength",
        "coaching preferences",
    ]
    asked: dict[str, float] = {}
    for i, section in enumerate(sections):
        y = 144 + i * 22.5
        row = tl.show(
            f"sec{i}",
            1.8 + i * 0.06,
            hidden="opacity:0;transform:translateX(-12px)",
            shown="opacity:1;transform:translateX(0)",
        )
        at = 2.5 + i * 0.66
        asked[section] = at
        scan = tl.show(f"scan{i}", at, lasts=0.12, until=at + 0.45)
        done = tl.show(f"done{i}", at + 0.45, lasts=0.2)
        scene.append(
            f'<g class="{row}"><rect class="{scan}" x="50" y="{y}" width="320" height="20" rx="5" fill="{GOLD_LIGHT}" '
            f'fill-opacity=".45"/>'
            f'<text class="mono" x="62" y="{y + 15}" font-size="12.5" fill="{MUTED}">{i + 1:>2}</text>'
            f'<text class="sans" x="90" y="{y + 15}" font-size="13.5" fill="{TEXT}">{section}</text>'
            f'<text class="sans {done}" x="358" y="{y + 15}" font-size="14" font-weight="700" text-anchor="end" '
            f'fill="{GOLD}">✓</text></g>'
        )

    # What it learns from the answers.
    facts = [
        ("devices and platforms", "devices", "Forerunner 255 · chest strap"),
        ("first sync", "last weeks", "14 runs · 4 weeks"),
        ("running history", "history", "3 years · 25 km a week"),
        ("goals", "goal", "10K under 55:00 in spring"),
        ("availability and life", "time", "4 runs + 1 strength a week"),
        ("health", "health", "calf strain in 2025, healed"),
    ]
    for i, (section, key, value) in enumerate(facts):
        y = 134 + i * 44
        chip = tl.show(
            f"fact{i}",
            asked[section] + 0.3,
            hidden="opacity:0;transform:translateX(-20px)",
            shown="opacity:1;transform:translateX(0)",
        )
        scene.append(
            f'<g class="{chip}"><rect x="420" y="{y}" width="340" height="36" rx="18" fill="{CARD}" stroke="{GOLD}"/>'
            f'<text class="sans" x="438" y="{y + 23}" font-size="13" font-weight="700" fill="{GOLD_DARK}">{key}</text>'
            f'<text class="sans" x="528" y="{y + 23}" font-size="13" fill="{TEXT}">{value}</text></g>'
        )

    # What it writes: the settings first (the repository is set up before the questions), the
    # weeks from the first sync, the profile at the end.
    files = [
        (
            ".pheidippides/config.yml",
            134,
            1.9,
            [(0, "athlete:", ""), (1, "language:", " en"), (0, "site:", " {dir: docs}")],
        ),
        (
            "athlete-profile.md",
            280,
            9.9,
            [
                (0, "## Goals", ""),
                (0, "- 10K under 55:00 in spring", ""),
                (0, "## Availability and life", ""),
                (0, "- 4 runs + 1 strength a week", ""),
            ],
        ),
    ]
    n = 0
    for name, top, at, lines in files:
        height = 46 + (len(lines) - 1) * 19 + 14
        card = tl.show(
            f"file{n}", at, hidden="opacity:0;transform:translateY(8px)", shown="opacity:1;transform:translateY(0)"
        )
        scene.append(
            f'<g class="{card}"><rect x="800" y="{top}" width="360" height="{height}" rx="12" fill="{CARD}" '
            f'stroke="{BORDER}" stroke-width="1.5"/>'
            f'<text class="mono" x="816" y="{top + 24}" font-size="13" font-weight="700" fill="{NAVY}">'
            f"{name}</text></g>"
        )
        for j, (indent, key, value) in enumerate(lines):
            y = top + 46 + j * 19
            start = at + 0.4 + j * 0.3
            grow = tl.grow(f"write{n}", start, start + 0.28)
            heading = key.startswith("#")
            scene.append(
                f'<clipPath id="clip{n}"><rect class="grow {grow}" x="816" y="{y - 14}" width="336" height="19"/>'
                f"</clipPath>"
                f'<text class="mono" clip-path="url(#clip{n})" x="{816 + indent * 16}" y="{y}" font-size="12.5" '
                f'fill="{NAVY if key.endswith(":") or heading else TEXT}" font-weight="{700 if heading else 400}">'
                f'{key}<tspan fill="{TEXT}">{value}</tspan></text>'
            )
            n += 1
        n += 1
    weeks = tl.show(
        "weeks",
        asked["first sync"] + 0.5,
        hidden="opacity:0;transform:translateY(-6px)",
        shown="opacity:1;transform:translateY(0)",
    )
    scene.append(
        f'<g class="{weeks}"><rect x="800" y="242" width="360" height="28" rx="14" fill="{PAPER}" stroke="{GOLD}"/>'
        f'<text class="mono" x="816" y="261" font-size="12.5" fill="{NAVY}">training-log/week-1…4.md</text>'
        f'<text class="sans" x="1144" y="261" font-size="12.5" font-weight="700" text-anchor="end" '
        f'fill="{GOLD_DARK}">✓ synced</text></g>'
    )

    label = (
        "Pheidippides' onboarding: you type /pheidippides:running-coach let's start; the coach sets up "
        ".pheidippides/config.yml, then goes through the profile one section at a time, from personal data to "
        "coaching preferences, syncs the last four weeks of runs from Garmin into training-log, learns your devices, "
        "history, goal, available time and health, and writes athlete-profile.md."
    )
    body = "".join(static) + f'<g class="{tl.fade_out("scene")}">{"".join(scene)}</g>'
    return svg_document(label, tl.css(), body)


def week() -> str:
    """
    A week: every session done and reviewed, the health coach watching, the week reviewed and the
    next one on the watch.

    Returns:
        The SVG document
    """
    tl = Timeline(length=14.0, fade=12.6)
    scene = terminal(tl, "/pheidippides:running-coach let's review the week", 40, 1120, (0.3, 1.8))
    scene.append(terminal_result(tl.show("reviewed", 10.4), "✓ week reviewed · next week on the watch", 1140))
    static = [small_label(40, 124, "THIS WEEK")]

    days = [
        ("MON", "Rest", "recovery", ("●", GREEN, "HRV in range")),
        ("TUE", "Tempo", "3 km @ 6:05-6:25", ("✓", GOLD, "3.0 km · 6:19")),
        ("WED", "Easy", "6 km, HR &lt; 140", ("✓", GOLD, "6.2 km · HR 136")),
        ("THU", "Reps", "6×400 m @ 5:30", ("✓", GOLD, "6 of 6 · 5:31")),
        ("FRI", "Strength", "legs and core", ("✓", GOLD, "done · RPE 6")),
        ("SAT", "Rest", "or a walk", ("●", GREEN, "calf: green")),
        ("SUN", "Long", "10 km, easy", ("✓", GOLD, "10.4 km · HR 139")),
    ]
    for i, (day, session, detail, (mark, color, result)) in enumerate(days):
        x = 40 + i * 162
        static.append(
            f'<rect x="{x}" y="134" width="148" height="118" rx="10" fill="{CARD}" stroke="{BORDER}" stroke-width="1.5"/>'
            f'<text class="sans" x="{x + 14}" y="156" font-size="11.5" font-weight="700" letter-spacing="1.5" '
            f'fill="{MUTED}">{day}</text>'
            f'<text class="sans" x="{x + 14}" y="182" font-size="16" font-weight="700" fill="{NAVY}">{session}</text>'
            f'<text class="sans" x="{x + 14}" y="202" font-size="12" fill="{MUTED}">{detail}</text>'
        )
        at = 2.1 + i * 0.75
        done = tl.show(f"day{i}", at, hidden="opacity:0;transform:translateY(4px)", shown="opacity:1;transform:translateY(0)")
        frame = tl.show(f"frame{i}", at, lasts=0.25)
        scene.append(
            f'<rect class="{frame}" x="{x}" y="134" width="148" height="118" rx="10" fill="none" stroke="{GOLD}" '
            f'stroke-width="2"/>'
            f'<g class="{done}"><line x1="{x + 14}" y1="216" x2="{x + 134}" y2="216" stroke="{BORDER}"/>'
            f'<text class="sans" x="{x + 14}" y="238" font-size="12.5" fill="{TEXT}">'
            f'<tspan fill="{color}" font-weight="700">{mark}</tspan> {result}</text></g>'
        )

    # The week review: the outcome in one line.
    summary = tl.show("summary", 7.6, hidden="opacity:0;transform:scaleX(.96)", shown="opacity:1;transform:scaleX(1)")
    scene.append(
        f'<g class="pop {summary}"><rect x="40" y="264" width="1120" height="36" rx="18" fill="{NAVY}"/>'
        f'<text class="sans" x="600" y="287" font-size="14.5" text-anchor="middle" fill="{PAPER}">'
        f'<tspan fill="{GOLD_LIGHT}" font-weight="700">Week 12 ✓</tspan>  25.6 km of 25 planned · load in range · '
        f"recovery good · next: Tempo +500 m, same pace</text></g>"
    )

    # The next week, on the watch.
    nxt = tl.show("nextlabel", 8.4)
    scene.append(f'<g class="{nxt}">{small_label(40, 326, "NEXT WEEK · ON THE WATCH")}</g>')
    upcoming = [
        ("MON", "Rest", ""),
        ("TUE", "Easy", "6 km"),
        ("WED", "Strength", ""),
        ("THU", "Tempo", "3.5 km"),
        ("FRI", "Easy", "5 km"),
        ("SAT", "Rest", ""),
        ("SUN", "Long", "11 km"),
    ]
    for i, (day, session, detail) in enumerate(upcoming):
        x = 40 + i * 162
        cls = tl.show(
            f"up{i}",
            8.5 + i * 0.12,
            hidden="opacity:0;transform:translateX(30px)",
            shown="opacity:1;transform:translateX(0)",
        )
        badge = ""
        if session != "Rest":
            on = tl.show(f"on{i}", 9.4 + i * 0.12, hidden="opacity:0;transform:scale(.4)", shown="opacity:1;transform:scale(1)")
            badge = f'<g class="pop {on}">{watch(x + 128, 362, 11, "")}</g>'
        scene.append(
            f'<g class="{cls}"><rect x="{x}" y="336" width="148" height="56" rx="10" fill="{LANE}" stroke="{BORDER}"/>'
            f'<text class="sans" x="{x + 14}" y="356" font-size="11.5" font-weight="700" letter-spacing="1.5" '
            f'fill="{MUTED}">{day}</text>'
            f'<text class="sans" x="{x + 14}" y="379" font-size="14" font-weight="700" fill="{OFF if session == 'Rest' else NAVY}">'
            f'{session}<tspan font-weight="400" fill="{MUTED}"> {detail}</tspan></text></g>{badge}'
        )

    label = (
        "A week with Pheidippides: you type /pheidippides:running-coach let's review the week; the days light up "
        "one by one, a Tempo of 3 km at 6:19, an easy 6.2 km at HR 136, 6 reps of 400 m, a strength session, a long "
        "run of 10.4 km, with the health coach's HRV and calf checks on the rest days; the week is reviewed, 25.6 km "
        "of 25 planned with the load in range, and the next week, with Thursday's Tempo 500 m longer, goes on the "
        "watch."
    )
    body = "".join(static) + f'<g class="{tl.fade_out("scene")}">{"".join(scene)}</g>'
    return svg_document(label, tl.css(), body)


def main() -> None:
    """Write every scene to docs/assets/."""
    OUT.mkdir(parents=True, exist_ok=True)
    for name, scene in [("hero", hero), ("install", install), ("onboarding", onboarding), ("week", week)]:
        (OUT / f"{name}.svg").write_text(scene(), encoding="utf-8")


if __name__ == "__main__":
    main()
