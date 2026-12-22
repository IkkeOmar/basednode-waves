#!/usr/bin/env python3
"""Four small flow figures for the "what I build" tab panels on index.html.

One visual grammar for all four: a trigger tile on the left, the agent hexagon
in the middle, the result tile on the right, joined by thin arrows. Palette
and stroke weights follow the rest of the site (purple/cyan, 1.4 stroke).

    python3 tools/sysfigs.py            # prints the four svg strings
    python3 tools/sysfigs.py --inject   # writes them into index.html
"""
import math
import re
import sys

P = "var(--accent)"
C = "var(--accent-2)"
T = "var(--text)"
T2 = "var(--text-2)"
T3 = "var(--text-3)"
L = "var(--line-2)"

W, H = 300, 176


def hexagon(cx, cy, r):
    pts = []
    for i in range(6):
        a = math.pi / 180 * (60 * i - 90)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def star(cx, cy, r, ri=None):
    ri = r * 0.42 if ri is None else ri
    pts = []
    for i in range(10):
        a = math.pi / 180 * (36 * i - 90)
        rr = r if i % 2 == 0 else ri
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return " ".join(pts)


def arrow(x1, x2, y=88):
    return (
        f'<path d="M{x1} {y}H{x2 - 6}" stroke="{T3}" stroke-opacity="0.55" stroke-width="1.3" fill="none"/>'
        f'<path d="M{x2 - 7} {y - 3.6}L{x2} {y}L{x2 - 7} {y + 3.6}" stroke="{T3}" stroke-opacity="0.65" '
        f'stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def tile(x, y, w=62, h=62):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="13" fill="rgba(255,255,255,0.035)" '
        f'stroke="{L}"/>'
    )


def agent(cx=150, cy=88, gid="g"):
    r = 21
    return (
        f'<polygon points="{hexagon(cx, cy, r)}" fill="rgba(124,92,252,0.14)" stroke="url(#{gid})" stroke-width="1.6"/>'
        f'<circle cx="{cx}" cy="{cy}" r="6.2" fill="url(#{gid})"/>'
        f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="none" stroke="{P}" stroke-opacity="0.35" stroke-width="1"/>'
    )


def defs(gid):
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#7c5cfc"/><stop offset="1" stop-color="#38bdf8"/>'
        f'</linearGradient></defs>'
    )


def wrap(body, gid, label):
    return (
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{label}" class="sysfig">'
        + defs(gid)
        + body
        + "</svg>"
    )


def call():
    gid = "sysgCall"
    b = [tile(8, 87), tile(230, 87), agent(gid=gid), arrow(72, 122), arrow(178, 230)]
    # trigger: handset with missed-call arcs
    b.append(
        f'<g transform="translate(8 87)">'
        f'<g transform="translate(11 14) scale(1.55)">'
        f'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.1 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.9.7 2.8a2 2 0 0 1-.4 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.4 1.8.6 2.8.7a2 2 0 0 1 1.7 2z" '
        f'fill="none" stroke="{C}" stroke-width="1.15" stroke-linejoin="round" stroke-linecap="round"/>'
        f'</g>'
        f'<path d="M43 15a9 9 0 0 1 5.4 5.2" fill="none" stroke="{C}" stroke-opacity="0.8" stroke-width="1.4" stroke-linecap="round"/>'
        f'<path d="M47 9.5a15 15 0 0 1 9 8.8" fill="none" stroke="{C}" stroke-opacity="0.45" stroke-width="1.4" stroke-linecap="round"/>'
        f'</g>'
    )
    # result: calendar with one booked slot
    b.append(
        f'<g transform="translate(230 87)">'
        f'<rect x="8" y="9" width="46" height="44" rx="7" fill="none" stroke="{T2}" stroke-width="1.5"/>'
        f'<path d="M8 22H54" stroke="{T2}" stroke-width="1.4"/>'
        f'<path d="M19 5v8M43 5v8" stroke="{T2}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<rect x="15" y="29" width="14" height="11" rx="3" fill="{P}" fill-opacity="0.85"/>'
        f'<rect x="33" y="29" width="14" height="11" rx="3" fill="none" stroke="{T3}" stroke-width="1.1"/>'
        f'<rect x="15" y="42" width="14" height="4" rx="2" fill="none" stroke="{T3}" stroke-width="1"/>'
        f'</g>'
    )
    return wrap("".join(b), gid, "Missed call becomes a booked slot in the calendar")


def invoice():
    gid = "sysgInv"
    b = [tile(8, 87), tile(230, 87), agent(gid=gid), arrow(72, 122), arrow(178, 230)]
    # trigger: document with lines
    b.append(
        f'<g transform="translate(8 87)">'
        f'<path d="M18 8h20l10 10v36H18z" fill="none" stroke="{C}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M38 8v10h10" fill="none" stroke="{C}" stroke-width="1.4" stroke-linejoin="round"/>'
        f'<path d="M25 28h14M25 34h18M25 40h11" stroke="{C}" stroke-opacity="0.7" stroke-width="1.3" stroke-linecap="round"/>'
        f'</g>'
    )
    # result: ledger rows, one balanced
    b.append(
        f'<g transform="translate(230 87)">'
        f'<path d="M8 14h46M8 25h46" stroke="{T3}" stroke-opacity="0.5" stroke-width="1.1"/>'
        f'<path d="M8 36h46M8 47h46" stroke="{T3}" stroke-opacity="0.35" stroke-width="1.1"/>'
        f'<path d="M14 14v33" stroke="{T3}" stroke-opacity="0.3" stroke-width="1"/>'
        f'<circle cx="42" cy="30" r="8" fill="{P}" fill-opacity="0.16" stroke="{P}" stroke-width="1.3"/>'
        f'<path d="M38.2 30.2l2.7 2.8 5-5.4" fill="none" stroke="{T}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g>'
    )
    return wrap("".join(b), gid, "A scanned invoice posted as a balanced ledger entry")


def reviews():
    gid = "sysgRev"
    b = [tile(8, 87), tile(230, 87), agent(gid=gid), arrow(72, 122), arrow(178, 230)]
    # trigger: calendar with a tick
    b.append(
        f'<g transform="translate(8 87)">'
        f'<rect x="9" y="10" width="44" height="42" rx="7" fill="none" stroke="{C}" stroke-width="1.5"/>'
        f'<path d="M9 22H53M20 6v8M42 6v8" stroke="{C}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<path d="M22 36l6 6 12-13" fill="none" stroke="{T}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g>'
    )
    # result: a review card with five stars
    stars = "".join(
        f'<polygon points="{star(16 + i * 7.6, 28, 3.4)}" fill="{C}"/>' for i in range(5)
    )
    b.append(
        f'<g transform="translate(230 87)">'
        f'<path d="M9 12h44a6 6 0 0 1 6 6v16a6 6 0 0 1-6 6H30l-8 8v-8H9a6 6 0 0 1-6-6V18a6 6 0 0 1 6-6z" '
        f'fill="rgba(124,92,252,0.10)" stroke="{P}" stroke-width="1.4"/>'
        f'{stars}'
        f'</g>'
    )
    return wrap("".join(b), gid, "A finished job becomes a public review")


def ads():
    gid = "sysgAds"
    b = [tile(8, 87), tile(230, 87), agent(gid=gid), arrow(72, 122), arrow(178, 230)]
    # trigger: three spend bars, one tall
    b.append(
        f'<g transform="translate(8 87)">'
        f'<path d="M12 48h40" stroke="{T3}" stroke-opacity="0.5" stroke-width="1.2"/>'
        f'<rect x="16" y="30" width="8" height="18" rx="2.5" fill="{C}" fill-opacity="0.85"/>'
        f'<rect x="28" y="12" width="8" height="36" rx="2.5" fill="{P}" fill-opacity="0.9"/>'
        f'<rect x="40" y="36" width="8" height="12" rx="2.5" fill="none" stroke="{T3}" stroke-width="1.2"/>'
        f'</g>'
    )
    # result: sliders, budget shifted
    b.append(
        f'<g transform="translate(230 87)">'
        f'<path d="M12 20h40M12 35h40M12 50h40" stroke="{T3}" stroke-opacity="0.35" stroke-width="1.2"/>'
        f'<circle cx="42" cy="20" r="4.6" fill="{P}"/>'
        f'<circle cx="22" cy="35" r="4.6" fill="{C}"/>'
        f'<circle cx="34" cy="50" r="4.6" fill="none" stroke="{T3}" stroke-width="1.3"/>'
        f'</g>'
    )
    return wrap("".join(b), gid, "Ad spend moved to the campaigns that convert")


FIGS = {"call": call(), "invoice": invoice(), "reviews": reviews(), "ads": ads()}


def inject():
    path = "/home/omar/2026-12-20/basednode-waves/index.html"
    h = open(path, encoding="utf-8").read()
    for key in ("call", "invoice", "reviews", "ads"):
        start = h.index(f'data-sys-panel="{key}"')
        end = h.index("</div>\n", h.index('sys__foot', start))
        seg = h[start:end]
        seg2 = re.sub(r'<div class="sys__fig">.*?</div>\n?\s*', "", seg, flags=re.S)
        marker = seg2.index('<div class="sys__foot">')
        fig = f'<div class="sys__fig">{FIGS[key]}</div>\n            '
        seg2 = seg2[:marker] + fig + seg2[marker:]
        h = h[:start] + seg2 + h[end:]
    open(path, "w", encoding="utf-8").write(h)
    print("injected")


if __name__ == "__main__":
    if "--inject" in sys.argv:
        inject()
    else:
        print("\n\n".join(FIGS.values()))
