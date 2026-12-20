"""Brand marks, glyphs, icons, strips and the hero figure for the redesign.

Same contract as the live site: the class names that styles.css animates and
colours are kept, only the geometry changes, so nothing in the CSS or app.js
needs to know that the artwork was redrawn.
"""
import math
import random
import re

from qmotifs import (P, C, B, T, T2, T3, LINE, SURF, BG, WHITE, SW, SW2,
                     node, ring, line, path, rect, arrow, wave, packet, barrier,
                     levels, lattice, honeycomb, fringes, curve, well, orbital,
                     retext, svg, f)

# --------------------------------------------------------------------- the mark
# One atom that is also a network: a nucleus wrapped in an electron cloud,
# three bonds out to three nodes, and a faint shell joining the nodes.
CX = CY = 32
SHELL_R = 24
HUB_R = 6.5
SAT_R = 3.6
NODE_ANG = (-90, 30, 150)


def _nodes():
    out = []
    for a in NODE_ANG:
        r = math.radians(a)
        out.append((CX + SHELL_R * math.cos(r), CY + SHELL_R * math.sin(r)))
    return out


def _bond_paths(nodes):
    """Bonds run from the edge of the nucleus to the edge of each node."""
    out = []
    for x, y in nodes:
        dx, dy = x - CX, y - CY
        d = math.hypot(dx, dy)
        ux, uy = dx / d, dy / d
        x1, y1 = CX + ux * (HUB_R + 0.3), CY + uy * (HUB_R + 0.3)
        x2, y2 = CX + ux * (d - SAT_R - 0.3), CY + uy * (d - SAT_R - 0.3)
        out.append(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}")
    return out


def _cloud(n=30, seed=11):
    """Probability-density dots: dense and bright near the nucleus, thin at the rim."""
    rnd = random.Random(seed)
    inner, outer = HUB_R + 1.6, SHELL_R + 1.6
    dots = []
    for _ in range(n):
        t = rnd.random() ** 0.72
        rad = inner + (outer - inner) * t
        ang = rnd.uniform(0, 2 * math.pi)
        dots.append((CX + rad * math.cos(ang), CY + rad * math.sin(ang),
                     1.25 - 0.75 * t, 0.78 - 0.62 * t))
    return dots


def mark_body():
    nodes = _nodes()
    cloud = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" style="--o:{op:.2f}"/>'
                    for x, y, r, op in _cloud())
    shell = f'<circle class="logo__shell" cx="{CX}" cy="{CY}" r="{SHELL_R}"/>'
    links = "".join(f'<path d="{d}"/>' for d in _bond_paths(nodes))
    sats = "".join(f'<circle class="logo__sat" cx="{f(x)}" cy="{f(y)}" r="{SAT_R}"/>' for x, y in nodes)
    return (f'<g class="logo__cloud">{cloud}</g>{shell}'
            f'<g class="logo__links">{links}</g><g class="logo__sats">{sats}</g>'
            f'<circle class="logo__hub" cx="{CX}" cy="{CY}" r="{HUB_R}"/>')


def mark():
    return ('<svg class="logo__mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
            + mark_body() + "</svg>")


def favicon():
    nodes = _nodes()
    cloud = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#7c5cfc" '
                    f'fill-opacity="{op:.2f}"/>' for x, y, r, op in _cloud())
    links = "".join(f'<path d="{d}"/>' for d in _bond_paths(nodes))
    sats = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{SAT_R}"/>' for x, y in nodes)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" '
            'aria-label="BasedNode">\n'
            '  <rect width="64" height="64" rx="14" fill="#0b0d17"/>\n'
            f'  <g>{cloud}</g>\n'
            f'  <circle cx="{CX}" cy="{CY}" r="{SHELL_R}" fill="none" stroke="#ffffff" '
            'stroke-opacity="0.22" stroke-width="1"/>\n'
            f'  <g fill="none" stroke="#7c5cfc" stroke-opacity="0.8" stroke-width="2.2" '
            f'stroke-linecap="round">{links}</g>\n'
            f'  <g fill="#f3f0ea">{sats}</g>\n'
            f'  <circle cx="{CX}" cy="{CY}" r="{HUB_R}" fill="#7c5cfc"/>\n'
            '</svg>\n')


# ------------------------------------------------------------- section glyphs
def glyph(kind):
    """32x24 glyphs for the four steps and the section header."""
    if kind == "slit":
        o = [wave(2, 12, 10, 3, 1.2, 0, T2, 1.2)]
        o.append(line(13, 4, 13, 9.5, T2, 1.4))
        o.append(line(13, 14.5, 13, 20, T2, 1.4))
        o.append(line(13, 9.5, 13, 14.5, T2, 1.4))
        o.append(fringes(17, 4, 13, 16, [0.25, 0.5, 1.0, 0.5, 0.25], P, T2, sw=1.6))
        return "".join(o)
    if kind == "couple":
        o = []
        for i, y in enumerate((4.5, 9.5, 14.5, 19.5)):
            o.append(ring(4, y, 1.4, T2, 1.2))
            o.append(line(6, y, 20, 12, T2, 1.1))
        o.append(node(22, 12, 2.6, P))
        return "".join(o)
    if kind == "well":
        o = [path("M6 3V20H26V3", T2, 1.4)]
        o.append(line(10, 13, 22, 13, P, 1.5))
        o.append(node(16, 13, 2.2, P))
        return "".join(o)
    if kind == "defect":
        o = []
        for r_ in range(3):
            for c in range(4):
                x, y = 5 + c * 7.5, 5 + r_ * 7
                if (c, r_) in ((1, 1), (3, 0)):
                    o.append(ring(x, y, 2.0, P, 1.2, dash="1.4 1.4"))
                else:
                    o.append(ring(x, y, 1.5, T2, 1.2))
        for c in range(3):
            for r_ in range(3):
                o.append(line(5 + c * 7.5, 5 + r_ * 7, 12.5 + c * 7.5, 5 + r_ * 7, T2, 0.9))
        return "".join(o)
    if kind == "spectrum":
        o = []
        for i, y in enumerate((5, 9.5, 14, 18.5)):
            o.append(line(4, y, 20, y, P if i == 1 else T2, 1.3))
        o.append(arrow(24, 18.5, 24, 5, P, 1.2, 2.4))
        return "".join(o)
    return ""


def sec_glyph(kind, vb="0 0 32 24"):
    return (f'<svg class="sec__glyph" viewBox="0 0 32 24" aria-hidden="true" focusable="false">'
            + glyph(kind) + "</svg>")


# ------------------------------------------------------------------ icons 24x24
def _ico(body):
    return ('<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true">{body}</svg>')


def icon(kind, cls="ico"):
    if kind == "packet":            # a wave packet: the call that arrives
        b = wave(3, 12, 18, 5, 1.5, 0, "currentColor", 1.7, env=(12, 4.5))
    elif kind == "peak":            # a resonance peak: found first
        b = (curve([(3, 18), (7, 17), (10, 12), (12, 4), (14, 12), (17, 17), (21, 18)], "currentColor", 1.7)
             + line(3, 21, 21, 21, "currentColor", 1.5))
    elif kind == "lattice":         # many small jobs, one lattice
        b = (lattice(5, 7, 3, 3, 7, 5, "currentColor", "currentColor", r=1.5, sw=1.3))
    elif kind == "levels":          # the numbers, as levels
        b = levels(4, 20, (6, 10.5, 15, 19.5), "currentColor", 1.7) + node(20, 10.5, 1.8, "currentColor")
    elif kind == "dot":             # your own setup: a quantum dot
        b = (path("M5 5V19H19V5", "currentColor", 1.7) + line(9, 12, 15, 12, "currentColor", 1.7)
             + node(12, 12, 2.2, "currentColor"))
    elif kind == "atom":            # one agent inside your systems
        b = (orbital(12, 12, 9, 4.2, 0, "currentColor", 1.6) +
             orbital(12, 12, 9, 4.2, 90, "currentColor", 1.6) + node(12, 12, 2.4, "currentColor"))
    elif kind == "orbital":         # a single shell with one electron
        b = (orbital(12, 12, 9, 5.2, -28, "currentColor", 1.6) + node(19.6, 8.2, 2.2, "currentColor"))
    elif kind == "gate":            # clear rules: a barrier with a gate
        b = (barrier(10, 5, 4, 6, "currentColor", 1.7, hatch=False) +
             barrier(10, 13, 4, 6, "currentColor", 1.7, hatch=False) +
             arrow(3, 12, 20, 12, "currentColor", 1.7, 3.0))
    elif kind == "flow":            # your work as one coherent flow
        b = wave(3, 12, 18, 4.5, 1.3, 0, "currentColor", 1.7)
    elif kind == "probe":           # what I build: a scanning probe over a surface
        b = (path("M12 4.5L8.5 13.5H15.5L12 4.5Z", "currentColor", 1.7) + line(3, 18.5, 21, 18.5, "currentColor", 1.7)
             + line(6, 21, 18, 21, "currentColor", 1.7) + node(12, 16.5, 1.6, "currentColor"))
    elif kind == "hex":             # trades: one cell of a honeycomb
        b = (path("M12 3L20 7.5V16.5L12 21L4 16.5V7.5L12 3Z", "currentColor", 1.7) +
             node(12, 12, 2.2, "currentColor"))
    else:
        b = ""
    return _ico(b).replace("{cls}", cls).replace("{body}", b)


# ------------------------------------------------------------------ the strips
def strip_calls(state):
    """216x28: seven sites on a baseline wave, occupied or vacant."""
    o = [wave(12, 14, 192, 3.2, 0.42, 0.0, "var(--line)", 1.2)]
    on = state == "after"
    for i in range(7):
        x = 24 + i * 28
        cls = "fig__slot fig__slot--on" if (on or i in (0, 2, 5)) else "fig__slot fig__slot--off"
        o.append(f'<circle class="{cls}" cx="{x}" cy="14" r="6"/>')
        if on or i in (0, 2, 5):
            o.append(f'<circle class="fig__pulse" cx="{x}" cy="14" r="6"/>')
    return ('<svg class="fig__art" viewBox="0 0 216 28" aria-hidden="true" focusable="false">'
            + "".join(o) + "</svg>")


def strip_week(state, texts):
    """240x30: a waveguide segment, decoherent before, coherent after."""
    o = []
    if state == "before":
        o.append('<rect class="wk-seg--hatch" x="4" y="6" width="146" height="18" rx="2"/>')
        o.append('<rect class="wk-seg--work" x="150" y="6" width="86" height="18" rx="2"/>')
        o.append('<rect class="wk-frame" x="4" y="6" width="232" height="18" rx="2"/>')
        o.append(wave(8, 15, 138, 4.5, 0.9, 0.0, "var(--text-3)", 1.1, op=0.9))
        o.append(wave(8, 15, 138, 4.5, 0.9, 2.4, "var(--text-3)", 1.1, op=0.6))
        o.append('<rect class="wk-plate" x="61" y="9" width="54" height="12" rx="2"/>')
        o.append(retext(texts[0], x=88, y=17.7))
        o.append('<rect class="wk-plate" x="166" y="9" width="54" height="12" rx="2"/>')
        o.append(retext(texts[1], x=193, y=17.7))
    else:
        o.append('<rect class="wk-seg--system" x="4" y="6" width="44" height="18" rx="2"/>')
        o.append('<rect class="wk-seg--work" x="48" y="6" width="188" height="18" rx="2"/>')
        o.append('<rect class="wk-frame" x="4" y="6" width="232" height="18" rx="2"/>')
        o.append(wave(52, 15, 180, 4.0, 0.5, 0.0, "var(--bg)", 1.2, op=0.9))
        o.append('<rect class="wk-plate" x="6" y="9" width="40" height="12" rx="2"/>')
        o.append(retext(texts[0], x=26, y=17.7))
        o.append('<rect class="wk-plate" x="114" y="9" width="54" height="12" rx="2"/>')
        o.append(retext(texts[1], x=141, y=17.7))
        o.append('<circle class="fig__packet" cx="120" cy="15" r="2.6"/>')
    return ('<svg class="fig__art" viewBox="0 0 240 30" aria-hidden="true" focusable="false">'
            + "".join(o) + "</svg>")


def strip_cost(texts):
    """240x104: cost against time, drawn as quantised steps."""
    o = ['<path class="fig__axis" d="M22 8V86"/>', '<path class="fig__axis" d="M22 86H228"/>',
         '<path class="fig__arrow" d="M223 82.5L228 86L223 89.5"/>']
    o.append(retext(texts[0], x=27, y=13))
    o.append(retext(texts[1], x=228, y=99))
    steps = [(22, 86), (52, 78), (52, 70), (86, 62), (86, 54), (124, 46), (124, 38), (166, 30), (166, 22), (218, 16)]
    o.append('<path class="fig__curve fig__curve--closed" d="M' +
             "L".join(f"{x} {y}" for x, y in steps) + '"/>')
    flat = [(22, 86), (60, 86), (60, 84), (110, 84), (110, 82), (160, 82), (160, 80), (218, 78)]
    o.append('<path class="fig__curve fig__curve--open" d="M' +
             "L".join(f"{x} {y}" for x, y in flat) + '"/>')
    o.append('<circle class="fig__origin" cx="22" cy="86" r="2.6"/>')
    o.append('<circle class="fig__run" cx="218" cy="16" r="2.6"/>')
    o.append(retext(texts[2], x=212, y=12))
    o.append(retext(texts[3], x=214, y=67))
    return ('<svg class="fig__art" viewBox="0 0 240 104" aria-hidden="true" focusable="false">'
            + "".join(o) + "</svg>")


# ------------------------------------------------------------------- the hero
HERO_NODES = {
    "fig_co1": (171, 60), "fig_co2": (289, 60), "fig_co3": (348, 162),
    "fig_co4": (289, 264), "fig_co5": (171, 264), "fig_co6": (112, 162),
}
ORBIT = (118, 42)
HUB = (230, 162, 30)


def hero(old_svg, texts):
    title = re.search(r"<title\b.*?</title>", old_svg, re.S)
    o = [title.group(0) if title else ""]
    cx, cy, hr = HUB
    for rot in (0, 60, 120):
        o.append(orbital(cx, cy, ORBIT[0], ORBIT[1], rot, "var(--line-2)", 1, dash="3 4", op=0.9))
    # bonds from the nucleus to each company node
    keys = list(HERO_NODES)
    for i, key in enumerate(keys):
        x, y = HERO_NODES[key]
        a = math.atan2(y - cy, x - cx)
        sx, sy = cx + hr * math.cos(a), cy + hr * math.sin(a)
        o.append(f'<path class="fig__link" style="--i:{i}" d="M{f(sx)} {f(sy)}L{f(x)} {f(y)}"/>')
    # the packets that travel out along the bonds
    o.append('<g class="fig__packets">')
    for i, key in enumerate(keys[1:]):
        x, y = HERO_NODES[key]
        a = math.atan2(y - cy, x - cx)
        sx, sy = cx + hr * math.cos(a), cy + hr * math.sin(a)
        o.append(f'<path class="fig__upacket" pathLength="100" style="--i:{i}" '
                 f'd="M{f(sx)} {f(sy)}L{f(x)} {f(y)}"/>')
    o.append("</g>")
    # peer link between two non-competing companies
    x1, y1 = HERO_NODES["fig_co2"]
    x2, y2 = HERO_NODES["fig_co3"]
    o.append(line(x1, y1, x2, y2, C, 1.4, dash="4 3"))
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    o.append(node(mx, my, 2.8, C))
    o.append(rect(336, 100, 116, 22, C, 1, fill=SURF, rx=11))
    o.append(retext(texts["fig_peer_tag"], x=394, y=114, fill=C))
    # the new upgrade arriving from the first company
    x1, y1 = HERO_NODES["fig_co1"]
    o.append(arrow(x1, y1, cx - 34, cy - 26, P, 1.6, 4.0))
    o.append(rect(40, 36, 92, 20, P, 1, fill=SURF, rx=10))
    o.append(retext(texts["fig_new_feat"], x=86, y=45.5, fill=WHITE))
    # the company nodes, then their labels exactly where they were
    for key in keys:
        x, y = HERO_NODES[key]
        o.append(f'<circle class="fig__node--mid" cx="{f(x)}" cy="{f(y)}" r="6"/>')
        o.append(node(x, y, 2.0, P))
    for key in keys:
        o.append(retext(texts[key], fill=T))
        o.append(retext(texts[key + "_s"], fill=T3))
    # the nucleus
    o.append('<g class="fig__hubgroup" style="--i:0">')
    o.append(f'<circle class="fig__hub" cx="{cx}" cy="{cy}" r="{hr}"/>')
    o.append(retext(texts["__hub"], x=cx, y=cy - 3, fill="var(--accent-ink)"))
    o.append(retext(texts["fig_hub_sub"], x=cx, y=cy + 11, fill=WHITE))
    o.append("</g>")
    return ('<svg class="fig__art fig__art--reuse" viewBox="0 0 460 330" role="img" '
            'aria-labelledby="figReuseTitle">' + "".join(o) + "</svg>")
