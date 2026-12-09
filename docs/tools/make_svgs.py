"""Generate the deck's diagrams as SVG files in ../images/.

Run from the repository root:  python3 docs/tools/make_svgs.py
Colours follow theme-ugent (UGent blue #1E64C8, yellow #FFD200, pale #E9F0FA).
Text uses the Panno font; deck.js inlines the SVGs so the webfont applies.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "images"
FONT = "PannoTextMedium, PannoTextLight, 'Helvetica Neue', Arial, sans-serif"
BLUE, YELLOW, PALE, BLACK, GREY, LIGHT = "#1E64C8", "#FFD200", "#E9F0FA", "#202020", "#646464", "#BBBBBB"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def doc(pid, w, h, title, desc, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{pid}-title {pid}-desc">',
        f"  <title id=\"{pid}-title\">{esc(title)}</title>",
        f"  <desc id=\"{pid}-desc\">{esc(desc)}</desc>",
        f'  <g font-family="{FONT}">',
        *["    " + line for line in body],
        "  </g>",
        "</svg>",
        "",
    ])


def text(x, y, s, size=26, fill=BLACK, anchor="middle", extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>'


# --- IPEM stack pyramids ----------------------------------------------------

LAYERS = [
    ("Debian", "care"), ("Caddy", "care"), ("Static file sharing", "static"),
    ("Puma (always-on process)", "care"), ("Ruby", "care"), ("Database", "care"),
    ("ImageMagick", "care"), ("Rails + gems", "care"),
]
KEEP_AFTER = {"Debian", "Caddy", "Static file sharing"}
STYLES = {
    "care": dict(fill=PALE, stroke=BLUE, dash=None, text=BLACK, bar=YELLOW),
    "static": dict(fill="#FFFFFF", stroke=BLUE, dash="8 6", text=BLUE, bar=None),
    "absent": dict(fill="none", stroke=LIGHT, dash="8 6", text="#AAAAAA", bar=None),
}


def pyramid(after):
    W, H, BASE_W, STEP_W, LH, GAP = 800, 640, 760, 70, 62, 10
    bottom = H - 16 - LH
    body = []
    for i, (name, kind) in enumerate(LAYERS):
        if after and name not in KEEP_AFTER:
            kind = "absent"
        st = STYLES[kind]
        w = BASE_W - i * STEP_W
        x, y = (W - w) / 2, bottom - i * (LH + GAP)
        dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
        body.append(f'<rect x="{x:g}" y="{y}" width="{w}" height="{LH}" rx="4" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"{dash}/>')
        if st["bar"]:
            body.append(f'<rect x="{x + 1:g}" y="{y + 1}" width="10" height="{LH - 2}" fill="{st["bar"]}"/>')
        deco = ' text-decoration="line-through"' if kind == "absent" else ""
        body.append(text(W / 2, y + 41, name, 30, st["text"], extra=deco))
    return W, H, body


def write_pyramids():
    names = ", ".join(n for n, _ in LAYERS)
    w, h, body = pyramid(False)
    (OUT / "ipem-stack-before.svg").write_text(doc(
        "before", w, h, "IPEM archive stack before: Ruby on Rails",
        f"Stack pyramid of the old IPEM archive Rails app, from the broad base up: {names}. "
        "All layers except static file sharing need active maintenance.", body))
    w, h, body = pyramid(True)
    (OUT / "ipem-stack-after.svg").write_text(doc(
        "after", w, h, "IPEM archive stack after: Pihka",
        "Only Debian, Caddy and static file sharing remain. Puma, Ruby, the database, ImageMagick "
        "and Rails with its gems are gone, shown as dashed outlines.", body))


# --- Anatomy of one research application ----------------------------------

def write_anatomy():
    W, H = 900, 640
    CX, CY, CW, CH, OFF = 20, 100, 760, 520, 36
    body = []
    # two cards behind the production card: development (furthest back) and test.
    # Each sits OFF px up and to the right; its label goes in the strip that stays visible.
    for k, label in ((2, "development"), (1, "test")):
        x, y = CX + k * OFF, CY - k * OFF
        body.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="10" fill="#FFFFFF" stroke="{BLUE}" stroke-width="2" stroke-opacity="0.6"/>')
        body.append(text(x + CW - 14, y + 26, label, 22, GREY, "end"))
    # front card: production
    body.append(f'<rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="10" fill="#FFFFFF" stroke="{BLUE}" stroke-width="3"/>')
    body.append(text(CX + 26, CY + 38, "production", 24, BLUE, "start"))
    boxes = [
        ("Web interface", 400, 170),
        ("Backend", 400, 280),
        ("Search engine", 180, 390), ("Cache", 620, 390),
        ("Database", 180, 500), ("Data mapping", 400, 500), ("Identity service", 620, 500),
    ]
    edges = [(0, 1), (1, 2), (1, 3), (1, 5), (1, 6), (2, 4), (5, 4)]
    BW, BH = 200, 64
    centre = {i: (x, y + BH / 2) for i, (_, x, y) in enumerate(boxes)}
    for a, b in edges:
        (x1, y1), (x2, y2) = centre[a], centre[b]
        body.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{BLUE}" stroke-width="2"/>')
    for name, x, y in boxes:
        body.append(f'<rect x="{x - BW / 2:g}" y="{y}" width="{BW}" height="{BH}" rx="4" fill="{PALE}" stroke="{BLUE}" stroke-width="2"/>')
        body.append(f'<rect x="{x - BW / 2 + 1:g}" y="{y + 1}" width="8" height="{BH - 2}" fill="{YELLOW}"/>')
        body.append(text(x + 4, y + 41, name, 26))
    body.append(text(400, 600, "+ operating system, web server, TLS, backups, monitoring", 22, GREY))
    (OUT / "app-anatomy.svg").write_text(doc(
        "anatomy", W, H, "Anatomy of one research application",
        "One application consists of a web interface, backend, search engine, cache, database, data-mapping layer "
        "and identity service, each needing care. Production is backed by separate test and development copies, "
        "which double or triple the maintenance.", body))


# --- PAPA lifecycle timeline -------------------------------------------------

def write_papa():
    W, H = 1600, 560
    y0, bh = 150, 110
    phases = [
        # name, x, width, fill, stroke, dash, text colour, duration, support lines
        ("Prospective", 20, 220, PALE, BLUE, None, BLUE, "before the proposal",
         ["Intake, service fiche", "Cost estimate, DMP", "Exit plan agreed"]),
        ("Active", 260, 420, BLUE, BLUE, None, "#FFFFFF", "funding period",
         ["Development, dev/test", "User support", "Security, monitoring, backups"]),
        ("Passive", 700, 420, PALE, BLUE, None, BLUE, "5 years after funding",
         ["Functionally frozen, read-only", "Security, monitoring, backups", "Simplified stack"]),
        ("Archive", 1280, 300, "#FFFFFF", BLUE, "8 6", BLUE, "open-ended",
         ["Interactive service stops", "Data + code deposited (PID)", "Domain redirects ≥ 2 years"]),
    ]
    body = []
    for name, x, w, fill, stroke, dash, tc, dur, lines in phases:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        body.append(f'<rect x="{x}" y="{y0}" width="{w}" height="{bh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="3"{d}/>')
        body.append(text(x + w / 2, y0 + 58, name, 40, tc))
        body.append(text(x + w / 2, y0 + 94, dur, 24, tc if tc != "#FFFFFF" else "#FFFFFF"))
        for j, line in enumerate(lines):
            body.append(text(x + w / 2, y0 + bh + 60 + j * 38, line, 25, GREY))
    # renewable extension of the passive phase
    body.append(f'<rect x="1130" y="{y0 + 14}" width="130" height="{bh - 28}" rx="6" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 6"/>')
    body.append(text(1195, y0 + 50, "+3 years", 24, BLUE))
    body.append(text(1195, y0 + 80, "renewable", 20, GREY))
    # time axis
    body.append(f'<line x1="20" y1="{y0 - 40}" x2="1560" y2="{y0 - 40}" stroke="{GREY}" stroke-width="2"/>')
    body.append(f'<path d="M1560 {y0 - 48} L1580 {y0 - 40} L1560 {y0 - 32} z" fill="{GREY}"/>')
    body.append(text(20, y0 - 60, "time", 22, GREY, "start"))
    # evaluation markers at phase boundaries
    for x in (250, 690, 1270):
        body.append(f'<path d="M{x} {y0 - 58} l16 18 l-16 18 l-16 -18 z" fill="{YELLOW}" stroke="{BLACK}" stroke-width="1.5"/>')
    body.append(text(1570, y0 - 60, "◆ evaluation: extend · simplify · archive · transfer", 22, BLACK, "end"))
    (OUT / "papa-lifecycle.svg").write_text(doc(
        "papa", W, H, "PAPA lifecycle: Prospective, Active, Passive, Archive",
        "Four phases on a time axis. Prospective, before the proposal: intake, service fiche, cost estimate, DMP, "
        "exit plan. Active, the funding period: development, test environments, user support, security, monitoring, "
        "backups. Passive, five years after funding and renewable by three years: frozen and read-only with a "
        "simplified stack, security, monitoring and backups. Archive: the interactive service stops, data and code "
        "are deposited with a persistent identifier and the domain redirects for at least two years. At each "
        "transition an evaluation chooses between extend, simplify, archive or transfer.", body))


# --- Animated budget timeline (slide "Projects end, expectations do not") ------
#
# SMIL animation, ~16 s. Every animation is timed from the SVG's own clock (begin="Ns"),
# so deck.js can rewind and replay it with svg.setCurrentTime(0) + unpauseAnimations().
# All animations freeze at their end value; data-anim-end tells deck.js where the
# final frame is (used for print view and prefers-reduced-motion).

def write_budget_timeline():
    W, H, END = 1600, 560, 16
    X0, X_END, X_MAX = 100, 700, 1500          # track start, project end, right edge
    A0, A1 = 0.5, 7.0                           # phase A: funded years 0..4
    B0, B_SCALE, B1 = 8.0, 11.0, 14.0           # phase B: shrink project, add years
    SCALE = 0.12
    x_sliver = X0 + (X_END - X0) * SCALE        # where the project ends after shrinking
    YEARS = 4
    ease = 'calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.2 1"'

    def anim(attr, frm, to, begin, dur, extra=""):
        return f'<animate attributeName="{attr}" from="{frm}" to="{to}" begin="{begin:g}s" dur="{dur:g}s" fill="freeze" {extra}/>'

    def fade_in(begin, dur=0.4):
        return anim("opacity", 0, 1, begin, dur)

    def stepped_texts(items, x, y, size, fill, anchor="end", weight_font=None):
        """items: [(label, start)]; each label visible from its start until the next one."""
        out = []
        for i, (label, t) in enumerate(items):
            end = f' end="{items[i + 1][1]:g}s"' if i + 1 < len(items) else ""
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" visibility="hidden">{esc(label)}'
                       f'<set attributeName="visibility" to="visible" begin="{t:g}s"{end}/></text>')
        return out

    body = []
    # hatch pattern for unfunded maintenance
    body.append(f'<defs><pattern id="bt-hatch" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                f'<rect width="16" height="16" fill="#FFF5CC"/><rect width="7" height="16" fill="{YELLOW}"/></pattern></defs>')

    # --- row 1: headings and year counter
    body.append(text(X0, 62, "Project timeline", 28, GREY, "start"))
    year_steps = [(f"Year {k}", A0 + (A1 - A0) * k / YEARS) for k in range(YEARS + 1)]
    later = [5, 6, 8, 10, 15, 20, 30, 50, 75, 100]
    gaps = [0.8 * 0.82 ** i for i in range(len(later))]
    scale_g = (B1 - B0) / sum(gaps)
    t = B0
    for y, g in zip(later, gaps):
        year_steps.append((f"Year {y}", t))
        t += g * scale_g
    year_steps.append(("Year ∞", B1 + 0.4))
    body += stepped_texts(year_steps, X_MAX, 66, 56, BLUE)

    # --- row 2: timeline track
    TY, TH = 120, 44
    body.append(f'<line x1="{X0}" y1="{TY + TH / 2}" x2="{X_MAX}" y2="{TY + TH / 2}" stroke="#D0D0D0" stroke-width="3"/>')
    # expected-access segment (phase B): starts at the project end, which slides left as the project shrinks
    body.append(
        f'<rect x="{X_END}" y="{TY}" width="0" height="{TH}" fill="{PALE}" stroke="{BLUE}" stroke-width="2" stroke-dasharray="8 6">'
        + anim("x", X_END, x_sliver, B0, B_SCALE - B0, ease)
        + f'<animate attributeName="width" values="0;{X_MAX - x_sliver - 136:g};{X_MAX - x_sliver:g}" keyTimes="0;0.5;1" begin="{B0:g}s" dur="{B1 - B0:g}s" fill="freeze"/>'
        + "</rect>")
    body.append(f'<text x="{(X_MAX + X_END) / 2 + 150:g}" y="{TY + 30}" font-size="24" fill="{BLUE}" text-anchor="middle" opacity="0">'
                f'still expected online →{fade_in(B0 + 2.5, 0.6)}</text>')
    # funded segment + year ticks, shrinking horizontally around X0 in phase B
    funded = [f'<rect x="{X0}" y="{TY}" width="0" height="{TH}" fill="{BLUE}">' + anim("width", 0, X_END - X0, A0, A1 - A0) + "</rect>"]
    ticks = []
    for k in range(YEARS + 1):
        x = X0 + (X_END - X0) * k / YEARS
        ticks.append(f'<line x1="{x:g}" y1="{TY + TH + 6}" x2="{x:g}" y2="{TY + TH + 20}" stroke="{GREY}" stroke-width="2"/>')
        ticks.append(text(x, TY + TH + 48, str(k), 24, GREY))
    body.append(
        f'<g transform="translate({X0},0)"><g>'
        f'<animateTransform attributeName="transform" type="scale" from="1 1" to="{SCALE} 1" begin="{B0:g}s" dur="{B_SCALE - B0:g}s" fill="freeze" {ease}/>'
        f'<g transform="translate({-X0},0)">' + "".join(funded)
        + f'<g>{anim("opacity", 1, 0, B0 - 0.4, 0.4)}' + "".join(ticks) + "</g>"
        + "</g></g></g>")
    body.append(f'<text x="{X0}" y="{TY + TH + 48}" font-size="24" fill="{GREY}" text-anchor="start" opacity="0">'
                f'the {YEARS}-year project{fade_in(B_SCALE, 0.5)}</text>')
    # "Project ends" marker: appears at A1, slides left with the shrinking project
    body.append(
        f'<g opacity="0">{fade_in(A1, 0.4)}'
        f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{x_sliver - X_END:g} 0" begin="{B0:g}s" dur="{B_SCALE - B0:g}s" fill="freeze" {ease}/>'
        f'<line x1="{X_END}" y1="{TY - 26}" x2="{X_END}" y2="{TY + TH + 4}" stroke="{BLACK}" stroke-width="3"/>'
        + text(X_END + 10, TY - 8, "Project ends", 24, BLACK, "start") + "</g>")
    # playhead
    body.append(
        f'<circle cx="{X0}" cy="{TY + TH / 2}" r="15" fill="{YELLOW}" stroke="{BLACK}" stroke-width="2">'
        + anim("cx", X0, X_END, A0, A1 - A0)
        + f'<animate attributeName="cx" values="{X_END};{X_MAX - 136};{X_MAX}" keyTimes="0;0.5;1" begin="{B0:g}s" dur="{B1 - B0:g}s" fill="freeze"/>'
        + anim("opacity", 1, 0, B1, 0.6) + "</circle>")
    body.append(f'<text x="{X_MAX + 14}" y="{TY + TH / 2 + 14}" font-size="44" fill="{BLUE}" text-anchor="start" opacity="0">∞{fade_in(B1, 0.6)}</text>')

    # --- row 3: budget meter
    BY, BH, BW = 300, 50, X_MAX - X0
    body.append(text(X0, BY - 14, "Budget", 28, BLACK, "start"))
    body.append(f'<rect x="{X0}" y="{BY}" width="{BW}" height="{BH}" fill="#FFFFFF" stroke="#BBBBBB" stroke-width="2"/>')
    body.append(
        f'<rect x="{X0}" y="{BY}" width="{BW}" height="{BH}" fill="{BLUE}">'
        + anim("width", BW, 0, A0, A1 - A0)
        + f'<animate attributeName="fill" values="{BLUE};{BLUE};{YELLOW}" keyTimes="0;0.6;1" begin="{A0:g}s" dur="{A1 - A0:g}s" fill="freeze"/>'
        + "</rect>")
    pct = [("100 %", 0), ("75 %", A0 + (A1 - A0) * 0.25), ("50 %", A0 + (A1 - A0) * 0.5),
           ("25 %", A0 + (A1 - A0) * 0.75), ("€0", A1)]
    body += stepped_texts(pct, X_MAX, BY - 14, 30, BLUE)

    # --- row 4: unfunded maintenance, growing with the years
    UY = 420
    body.append(f'<g opacity="0">{fade_in(B0, 0.4)}' + text(X0, UY - 14, "Unfunded maintenance", 28, BLACK, "start")
                + f'<rect x="{X0}" y="{UY}" width="{BW}" height="{BH}" fill="none" stroke="#BBBBBB" stroke-width="2" stroke-dasharray="8 6"/>'
                + "</g>")
    body.append(
        f'<rect x="{X0}" y="{UY}" width="0" height="{BH}" fill="url(#bt-hatch)">'
        + f'<animate attributeName="width" from="0" to="{BW}" begin="{B0 + 0.4:g}s" dur="{B1 - B0:g}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.5 0 0.9 0.6"/>'
        + "</rect>")
    body.append(f'<text x="{X_MAX}" y="{UY - 14}" font-size="30" fill="{BLACK}" text-anchor="end" opacity="0">who pays?{fade_in(B1 + 0.4, 0.5)}</text>')

    # --- final line
    body.append(f'<text x="{W / 2:g}" y="{H - 14}" font-size="32" fill="{BLUE}" text-anchor="middle" opacity="0">'
                f'Expected online: indefinitely · Budget: €0{fade_in(B1 + 1.0, 0.8)}</text>')

    desc = ("Animation. A playhead moves along a project timeline from year 0 to year 4 while the budget bar drains "
            "from 100 percent to zero. At year 4 the project ends. The timeline then keeps going: the four-year project "
            "shrinks to a sliver, a dashed segment labelled still expected online grows to the right edge, the year counter "
            "races from 5 to 100 and on to infinity, and an unfunded maintenance bar fills up. "
            "Final message: expected online indefinitely, budget zero.")
    svg = doc("budget", W, H, "Projects end, expectations do not", desc, body)
    svg = svg.replace('role="img"', f'role="img" data-anim-end="{END}"', 1)
    (OUT / "budget-timeline.svg").write_text(svg)


# --- Software erosion under an AI storm -------------------------------------
#
# A cliff of software layers (application on top, data at the base) erodes on its
# exposed right side; the upper layers are worn back furthest and have shed debris.
# A storm cloud labelled "AI" drives wind, rain and hail into it. Rain, hail and wind
# loop forever (SMIL, repeatCount="indefinite"); deck.js pauses them off-slide.

def write_erosion():
    W, H, GROUND = 1600, 640, 600
    body = []

    # Layers bottom → top: (label, height, right edge, fill, text colour)
    layers = [
        ("Research data", 80, 860, BLUE, "#FFFFFF"),
        ("Database", 70, 790, "#5B8FDB", "#FFFFFF"),
        ("Runtime + OS", 70, 720, "#8FB2E6", BLACK),
        ("Framework + dependencies", 70, 640, "#BCD2F1", BLACK),
        ("Application", 70, 560, PALE, BLACK),
    ]
    # jagged offsets for the eroded right edge (deterministic)
    jag = [0, -18, 10, -26, 4, -12, 16, -22, 0]

    # --- weather behind the cliff, clipped to the storm area
    body.append('<defs>'
                '<clipPath id="er-sky"><rect x="560" y="190" width="1040" height="410"/></clipPath>'
                '</defs>')
    # Rain and hail: random points in one period strip, copied along the fall vector v.
    # Translating the whole set by v maps it onto itself, so the loop is seamless and
    # the drops look scattered instead of falling in rows.
    import random
    rnd = random.Random(7)

    def weather(n, vx, vy, x_range, make):
        base = [(rnd.uniform(*x_range), rnd.uniform(0, vy)) for _ in range(n)]
        items = []
        for j in range(-1, int(470 / vy) + 2):
            for (bx, by) in base:
                items.append(make(bx + j * vx, 150 + by + j * vy))
        return items

    def streak(vx, vy, length):
        n = (vx * vx + vy * vy) ** 0.5
        return -vx / n * length, -vy / n * length   # tail points back along the fall vector

    vx, vy = -130, 150                              # driven by the wind, into the cliff face
    tx, ty = streak(vx, vy, 28)
    drops = weather(80, vx, vy, (700, 1950),
                    lambda x, y: f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + tx:.0f}" y2="{y + ty:.0f}" stroke="#7FA6E0" stroke-width="4" stroke-linecap="round"/>')
    body.append('<g clip-path="url(#er-sky)"><g>'
                f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{vx} {vy}" dur="0.5s" repeatCount="indefinite"/>'
                + "".join(drops) + "</g></g>")
    hx, hy = -100, 200
    stones = weather(18, hx, hy, (700, 1900),
                     lambda x, y: f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="#FFFFFF" stroke="{GREY}" stroke-width="2"/>')
    body.append('<g clip-path="url(#er-sky)"><g>'
                f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{hx} {hy}" dur="0.7s" repeatCount="indefinite"/>'
                + "".join(stones) + "</g></g>")

    # --- the cliff of software layers, nibbled away from its exposed edge
    #
    # Each layer = a solid core (x 40 → core edge) + an "edge zone" tiled with chunks.
    # Chunks share their jittered corner points, so together they look like one solid
    # layer. Over ~15 s chunks break off from the outside in (one-shot, frozen at the
    # end), fall under 2D gravity (x linear, y = ½gt²), tumble, land on the first lower
    # ledge or the ground, and fade: the layer visibly loses material and the holes stay.
    import math
    G = 650.0
    GRAVITY = "0.333 0 0.667 0.333"             # cubic Bézier that is exactly y = x²
    # per layer: (eroding depth px, columns, start s, seconds per column, chance a chunk survives)
    erosion = {4: (280, 6, 0.6, 2.0, 0.10),     # application: eaten deepest, first
               3: (170, 4, 1.6, 2.6, 0.20),     # framework + dependencies
               2: (110, 3, 3.0, 3.2, 0.35),     # runtime + OS
               1: (50, 1, 6.0, 4.0, 0.55)}      # database: barely
    ROWS = 3

    y = GROUND
    geom = []                                   # (top, height, right edge, fill) per layer
    for k, (label, h, right, fill, tc) in enumerate(layers):
        geom.append((y - h, h, right, fill))
        y -= h

    def landing(k, x0, y0, vx):
        for j in range(k - 1, -1, -1):          # lower layers, nearest first
            ledge = geom[j][0]
            t = (2 * (ledge - y0) / G) ** 0.5
            if x0 + vx * t < geom[j][2] - erosion.get(j, (0,))[0] * 0.5:
                return ledge, t
        return GROUND, (2 * (GROUND - y0) / G) ** 0.5

    labels = []
    for k, (label, h, right, fill, tc) in enumerate(layers):
        top, _, _, _ = geom[k]
        bottom = top + h
        depth, cols, start, col_gap, survive = erosion.get(k, (0, 0, 0, 0, 1))
        core = right - depth
        # solid core
        body.append(f'<rect x="40" y="{top}" width="{core - 40}" height="{h}" fill="{fill}"/>')
        if cols:
            cw, ch = depth / cols, h / ROWS
            # shared corner grid; inner column fixed at the core, outer column jagged
            V = [[None] * (ROWS + 1) for _ in range(cols + 1)]
            for i in range(cols + 1):
                for j in range(ROWS + 1):
                    x = core + i * cw
                    yy = top + j * ch
                    if i == cols:
                        x = right + jag[(k + j) % len(jag)] * 0.8
                    elif i > 0:
                        x += rnd.uniform(-cw * 0.28, cw * 0.28)
                    if 0 < j < ROWS:
                        yy += rnd.uniform(-ch * 0.25, ch * 0.25)
                    V[i][j] = (x, yy)
            for i in range(cols):
                for j in range(ROWS):
                    quad = [V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]]
                    pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in quad)
                    cx = sum(q[0] for q in quad) / 4
                    cy = sum(q[1] for q in quad) / 4
                    stays = i == 0 and rnd.random() < survive * 2 or rnd.random() < survive
                    if stays:
                        body.append(f'<polygon points="{pts}" fill="{fill}" stroke="{fill}" stroke-width="1"/>')
                        continue
                    t_break = start + (cols - 1 - i) * col_gap + rnd.uniform(0, col_gap)
                    vx = rnd.uniform(20, 160)
                    y_land, t_fall = landing(k, cx, cy, vx)
                    dy = y_land - cy - ch * 0.35
                    dx = vx * t_fall
                    rot = rnd.choice([-1, 1]) * rnd.uniform(120, 360) * t_fall
                    t_land = t_break + t_fall
                    body.append(
                        f'<polygon points="{pts}" fill="{fill}" stroke="{fill}" stroke-width="1" stroke-linejoin="round">'
                        f'<set attributeName="stroke" to="{GREY}" begin="{t_break:.2f}s"/>'
                        f'<animateTransform attributeName="transform" type="translate" additive="sum" from="0 0" to="{dx:.1f} 0" begin="{t_break:.2f}s" dur="{t_fall:.2f}s" fill="freeze"/>'
                        f'<animateTransform attributeName="transform" type="translate" additive="sum" from="0 0" to="0 {dy:.1f}" begin="{t_break:.2f}s" dur="{t_fall:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="{GRAVITY}"/>'
                        f'<animateTransform attributeName="transform" type="rotate" additive="sum" from="0 {cx:.1f} {cy:.1f}" to="{rot:.0f} {cx:.1f} {cy:.1f}" begin="{t_break:.2f}s" dur="{t_fall:.2f}s" fill="freeze"/>'
                        f'<animate attributeName="opacity" from="1" to="0" begin="{t_land + 0.6:.2f}s" dur="0.4s" fill="freeze"/>'
                        "</polygon>")
        else:
            # untouched layer (research data): keep its natural jagged edge
            pts = [(40, bottom), (right + jag[k], bottom)]
            for sgm in range(1, 5):
                pts.append((right + jag[(k + sgm) % len(jag)], bottom - h * sgm / 4))
            pts.append((40, top))
            body.append(f'<polygon points="{" ".join(f"{px:g},{py:g}" for px, py in pts)}" fill="{fill}"/>')
        # thin white seam between layers
        body.append(f'<line x1="40" y1="{top}" x2="{core if cols else right}" y2="{top}" stroke="#FFFFFF" stroke-width="3"/>')
        labels.append(text(70, bottom - h / 2 + 10, label, 30, tc, "start"))
    body += labels                              # labels on top of everything in the cliff

    # debris from earlier erosion, piled at the foot of the cliff
    for (cx, cy, r, fill) in [(900, 586, 14, "#BCD2F1"), (935, 590, 10, PALE), (965, 588, 12, "#8FB2E6"),
                              (1000, 592, 8, PALE), (1030, 590, 9, "#BCD2F1"), (880, 572, 9, PALE),
                              (918, 568, 7, "#8FB2E6"), (1060, 593, 6, PALE)]:
        body.append(f'<polygon points="{cx - r},{cy + r * 0.6} {cx - r * 0.3},{cy - r} {cx + r},{cy - r * 0.2} {cx + r * 0.6},{cy + r * 0.6}" '
                    f'fill="{fill}" stroke="{GREY}" stroke-width="1"/>')
    body.append(f'<line x1="20" y1="{GROUND}" x2="1580" y2="{GROUND}" stroke="{GREY}" stroke-width="3"/>')

    # --- wind: dashed streams flowing right → left toward the cliff
    for k, (yy, x2) in enumerate([(250, 600), (330, 690), (410, 760)]):
        d = f"M1560 {yy} C 1300 {yy - 40}, 1050 {yy + 40}, {x2 + 40} {yy}"
        body.append(f'<path d="{d}" fill="none" stroke="{GREY}" stroke-width="4" stroke-linecap="round" stroke-dasharray="46 34" opacity="0.8">'
                    f'<animate attributeName="stroke-dashoffset" from="0" to="80" dur="{0.7 + k * 0.1:g}s" repeatCount="indefinite"/></path>')
        body.append(f'<path d="M{x2 + 52} {yy - 12} L{x2 + 30} {yy} L{x2 + 52} {yy + 12}" fill="none" stroke="{GREY}" stroke-width="4" stroke-linecap="round"/>')

    # --- the storm cloud, labelled AI
    cloud = [(1080, 130, 70), (1170, 100, 90), (1280, 115, 80), (1360, 150, 60), (1000, 165, 50),
             (1130, 175, 70), (1250, 180, 70)]
    body.append('<g fill="#3D4652">' + "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for cx, cy, r in cloud) + "</g>")
    body.append(text(1185, 180, "AI", 110, "#FFFFFF", extra=' font-weight="bold"'))
    # lightning bolt
    body.append(f'<polygon points="1300,215 1270,277 1296,277 1262,345 1330,261 1302,261 1326,215" fill="{YELLOW}">'
                '<animate attributeName="opacity" values="0;0;1;0;1;0;0" keyTimes="0;0.6;0.63;0.67;0.7;0.75;1" dur="4s" repeatCount="indefinite"/></polygon>')

    desc = ("A cliff built from software layers: research data at the base, then database, runtime and operating system, "
            "framework and dependencies, and the application on top. Its right side is eroded, the upper layers most, "
            "with debris at its foot; the data layer at the base holds. A dark storm cloud labelled AI drives wind, rain "
            "and hail into the cliff; chunks break off the upper layers, the application layer most, and fall, leaving the layers eaten away.")
    svg = doc("erosion", W, H, "Software erosion under an AI storm", desc, body)
    svg = svg.replace('role="img"', 'role="img" data-anim-end="16"', 1)   # print view: eroded state
    (OUT / "software-erosion.svg").write_text(svg)


if __name__ == "__main__":
    write_pyramids()
    write_anatomy()
    write_papa()
    write_budget_timeline()
    write_erosion()
    print("written to", OUT)
