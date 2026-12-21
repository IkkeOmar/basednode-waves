"""Service figures (sfig) for the BasedNode redesign.

Each composer receives the text elements of the figure it replaces and returns a
new <svg>. The text layer is preserved verbatim (same data-i18n keys, same
strings), only the drawing underneath changes: the UI mock becomes a physics
diagram in the same thin-stroke language as the rest of the site.
"""
import math
import re

from qmotifs import (P, C, B, T, T2, T3, LINE, SURF, BG, WHITE, SW, SW2,
                     node, ring, line, path, rect, arrow, wave, packet, barrier,
                     levels, lattice, honeycomb, fringes, curve, well, orbital,
                     chain, retext, svg, panel, f)


class Texts:
    """Retained text elements, addressable by i18n key or by document order."""

    def __init__(self, tags):
        self.tags = tags
        self.keys = {}
        for i, tag in enumerate(tags):
            m = re.search(r'data-i18n="([^"]+)"', tag)
            if m:
                self.keys[m.group(1)] = i

    def k(self, key, **kw):
        return retext(self.tags[self.keys[key]], **kw)

    def i(self, idx, **kw):
        return retext(self.tags[idx], **kw)

    def u(self, n, **kw):
        """The n-th text without an i18n key, in document order."""
        unkeyed = [t for t in self.tags if "data-i18n=" not in t.split(">", 1)[0]]
        return retext(unkeyed[n], **kw)


def _hdr(t, key, x, y, **kw):
    return t.k(key, x=x, y=y, **kw)


# ------------------------------------------------------------------ animation
def travel(d, dur=3.2, begin=0.0, r=1.5, fill=C):
    """A dot that runs along path d: the signal moving through the diagram."""
    return (f'<circle r="{f(r)}" fill="{fill}"><animateMotion dur="{dur}s" '
            f'begin="{begin}s" repeatCount="indefinite" path="{d}"/></circle>')


def pulse(tag, dur=2.6, begin=0.0, values="1;0.55;1"):
    """Make an existing self-closing element breathe in opacity."""
    if not tag.endswith("/>"):
        return tag
    name = tag[1:].split()[0].rstrip(">")
    anim = (f'<animate attributeName="opacity" values="{values}" dur="{dur}s" '
            f'begin="{begin}s" repeatCount="indefinite"/>')
    return tag[:-2] + ">" + anim + f"</{name}>"


def breathe(cx, cy, r, fill, dur=2.4, begin=0.0, grow=1.7):
    """A node that breathes, so the eye has somewhere to rest."""
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}">'
            f'<animate attributeName="r" values="{f(r)};{f(r * grow)};{f(r)}" dur="{dur}s" '
            f'begin="{begin}s" repeatCount="indefinite"/></circle>')


# --------------------------------------------------------------- 1 missed calls
def fig_missed(t):
    o = []
    o.append(_hdr(t, "f_mc_t1", 12, 18, fill=T3))
    o.append(_hdr(t, "f_mc_t2", 232, 18, fill=P, anchor="end"))
    # before: a wave train stopped by a high barrier
    o.append(wave(12, 46, 128, 5.5, 0.55, 0.0, T3, SW))
    o.append(barrier(146, 30, 9, 32, T3, SW))
    o.append(packet(96, 46, 44, 4.0, 0.55, 118, 9, T3, SW2, op=0.75))
    # the calls keep arriving and keep being stopped at the barrier
    o.append(travel("M12 46L140 46", dur=3.0, r=1.4, fill=T3))
    o.append(line(12, 62, 232, 62, LINE, SW2))
    # after: the barrier is low, the packets go through
    o.append(_hdr(t, "f_mc_t3", 12, 75, fill=T))
    o.append(t.u(0, x=232, y=75, fill=P, anchor="end"))
    o.append(wave(12, 96, 220, 6.5, 0.55, 0.0, P, SW))
    # after, they pass straight through
    o.append(travel("M12 96L232 96", dur=2.6, r=1.5, fill=P))
    o.append(barrier(146, 90, 9, 12, P, SW, hatch=False))
    o.append(line(12, 110, 232, 110, LINE, SW2))
    for x in (12, 122, 232):
        o.append(line(x, 107, x, 113, T3, SW2))
    o.append(t.u(1, x=12, y=118, fill=T3))
    o.append(t.u(2, x=122, y=118, fill=T3, anchor="middle"))
    o.append(t.u(3, x=232, y=118, fill=T3, anchor="end"))
    # the SMS as an emitted photon: a card with a node and an outgoing arrow
    o.append(panel(242, 26, 70, 88, P, SW, SURF, 4))
    o.append(breathe(250, 34, 2.2, P, dur=2.4))
    o.append(arrow(254, 34, 268, 34, P, SW2, 2.6))
    o.append(t.u(4, x=272, y=36, fill=P, size=6.6))
    o.append(t.k("f_mc_s1", x=250, y=52, fill=T, size=7.0))
    o.append(t.k("f_mc_s2", x=250, y=62, fill=T, size=7.0))
    o.append(t.k("f_mc_s3", x=250, y=72, fill=T, size=7.0))
    o.append(pulse(rect(256, 81, 44, 14, P, SW2, fill="var(--accent-text)", rx=7), dur=3.0))
    o.append(t.k("f_mc_btn", x=278, y=90.5, fill=BG, anchor="middle"))
    o.append(t.k("f_mc_sent", x=250, y=106, fill=T3, size=6.5))
    return svg("0 0 320 128", "".join(o),
               label="Wave packets stopped by a barrier before, passing through after")


# ------------------------------------------------------------- 2 local visibility
def fig_local(t):
    o = []
    o.append(_hdr(t, "f_loc_b", 10, 18, fill=T3))
    o.append(_hdr(t, "f_loc_a", 164, 18, fill=T))
    # before: a diffuse pattern, the site sits at #14
    before = [0.16, 0.22, 0.18, 0.26, 0.2, 0.3, 0.24, 0.2, 0.28, 0.22, 0.18, 0.26,
              0.2, 0.24, 0.16, 0.22, 0.18, 0.26, 0.2, 0.22, 0.16, 0.14]
    o.append(fringes(12, 28, 132, 56, before, T3, T3, sw=1.8))
    o.append(travel("M12 56L144 56", dur=3.8, r=1.3, fill=T3))
    o.append(line(12, 84, 144, 84, LINE, SW2))
    o.append(line(60, 28, 60, 90, T3, SW2, dash="2 2.5", op=0.8))
    o.append(ring(60, 90, 2.6, T3, SW2, dash="1.6 1.6"))
    o.append(t.k("f_loc_14", x=68, y=99, fill=T3))
    # after: three sharp principal maxima
    after = [0.2, 0.34, 0.92, 0.34, 0.2, 0.2, 0.36, 0.98, 0.36, 0.2, 0.22, 0.4, 0.86, 0.36, 0.2]
    o.append(fringes(164, 26, 146, 40, after, P, T3, sw=2.2))
    o.append(travel("M164 46L310 46", dur=3.0, r=1.4, fill=P))
    o.append(line(164, 66, 310, 66, LINE, SW2))
    o.append(node(184, 44, 7.5, "var(--accent-text)"))
    o.append(t.u(0, x=184, y=47, fill=BG, anchor="middle"))
    o.append(t.k("f_loc_p1", x=196, y=42, fill=T))
    o.append(t.k("f_loc_rev", x=196, y=52.5, fill=P))
    o.append(breathe(180, 76, 2.2, C, dur=2.4, begin=0.0))
    o.append(t.k("f_loc_p2", x=188, y=79, fill=T))
    o.append(breathe(180, 99, 2.2, C, dur=2.4, begin=0.6))
    o.append(t.k("f_loc_p3", x=188, y=102, fill=T3))
    return svg("0 0 320 128", "".join(o),
               label="A diffuse pattern before, three sharp maxima after")


# ------------------------------------------------------------------- 3 marketing
def fig_marketing(t):
    o = []
    o.append(_hdr(t, "f_mkt_b", 14, 15, fill=T3))
    # before: two sources out of phase, the sum cancels
    o.append(wave(14, 26, 186, 4.0, 0.42, 0.0, T3, SW2))
    o.append(wave(14, 26, 186, 4.0, 0.42, math.pi, T3, SW2, op=0.7))
    o.append(travel("M14 26L200 26", dur=3.6, r=1.3, fill=T3))
    o.append(line(14, 38, 200, 38, T3, SW2, dash="2 3", op=0.7))
    o.append(_hdr(t, "f_mkt_a", 14, 68, fill=T))
    # after: in phase, the sum adds up
    o.append(wave(14, 80, 186, 4.0, 0.42, 0.0, P, SW2))
    o.append(wave(14, 80, 186, 4.0, 0.42, 0.0, C, SW2, op=0.8))
    o.append(wave(14, 100, 186, 9.0, 0.42, 0.0, P, SW))
    o.append(travel("M14 80L200 80", dur=2.8, r=1.4, fill=C))
    o.append(node(262, 88, 8.5, "var(--accent-text)"))
    o.append(t.u(0, x=262, y=91, fill=BG, anchor="middle"))
    o.append(t.k("f_mkt_ok", x=262, y=106, fill=T, anchor="middle"))
    for i, x in enumerate((16, 24, 32)):
        o.append(node(x, 118, 1.9, C if i == 2 else T3))
    o.append(breathe(32, 118, 1.9, C, dur=2.2))
    o.append(t.k("f_mkt_ft", x=42, y=121, fill=T3))
    return svg("0 0 320 128", "".join(o),
               label="Two waves out of phase before, in phase after")


# -------------------------------------------------------------------- 4 workflow
def fig_workflow(t):
    o = []
    o.append(_hdr(t, "f_wf_b", 14, 15, fill=T3))
    # before: fourteen loose nodes, no phase relation
    xs = [16 + i * 21 for i in range(14)]
    ys = [30 + (7 if i % 2 else -5) + (3 if i % 3 == 0 else 0) for i in range(14)]
    for i in range(13):
        o.append(line(xs[i], ys[i], xs[i + 1], ys[i + 1], LINE, SW2, dash="2 2.5"))
    for x, y in zip(xs, ys):
        o.append(ring(x, y, 1.8, T3, SW2))
    # the loose chain wanders from node to node
    o.append(travel("M" + "L".join(f"{f(x)} {f(y)}" for x, y in zip(xs, ys)),
                    dur=4.2, r=1.3, fill=T3))
    o.append(line(14, 46, 306, 46, LINE, SW2))
    # after: one coherent flow through three couplers
    o.append(_hdr(t, "f_wf_a", 152, 60, fill=T))
    o.append(wave(152, 72, 154, 5.0, 0.5, 0.0, P, SW))
    o.append(travel("M152 72L306 72", dur=2.6, r=1.5, fill=C))
    for i, x in enumerate((164, 229, 294)):
        o.append(breathe(x, 72, 2.6, P, dur=2.4, begin=round(i * 0.5, 2)))
    o.append(t.k("f_wf_s1", x=164, y=86, fill=T3))
    o.append(t.k("f_wf_s2", x=229, y=86, fill=T3, anchor="middle"))
    o.append(t.k("f_wf_s3", x=294, y=86, fill=C, anchor="end"))
    o.append(t.k("f_wf_ft", x=306, y=114, fill=T3, anchor="end"))
    return svg("0 0 320 128", "".join(o),
               label="Fourteen loose nodes before, one coherent flow after")


# ---------------------------------------------------------------------- 5 agents
def fig_agents(t):
    o = []
    # quadrant 1: a parameter sweep, one point is the optimum
    o.append(_hdr(t, "f_ag_c1", 10, 15, fill=T2))
    o.append(lattice(16, 28, 6, 2, 20, 13, LINE, T3, accent={(3, 1)}))
    # the sweep scans the lattice, row by row
    o.append(travel("M16 28L116 28L16 41L116 41", dur=4.4, r=1.4, fill=C))
    o.append(t.u(0, x=112, y=42, fill=P, size=7.4))
    o.append(_hdr(t, "f_ag_c1s", 10, 61, fill=T3))
    o.append(line(160, 6, 160, 68, LINE, SW2))
    # quadrant 2: a replication curve against a target
    o.append(_hdr(t, "f_ag_c2", 176, 15, fill=T2))
    o.append(curve([(176, 48), (190, 40), (204, 34), (218, 30), (232, 28)], T3, SW2))
    o.append(curve([(176, 50), (190, 41), (204, 35), (218, 31), (232, 29)], P, SW))
    # the agent walks the curve toward the target
    o.append(travel("M176 50L190 41L204 35L218 31L232 29", dur=3.4, r=1.5, fill=B))
    o.append(t.u(1, x=240, y=33, fill=T3, size=6.6))
    o.append(t.u(2, x=240, y=44, fill=B, size=7.0))
    o.append(_hdr(t, "f_ag_c2s", 176, 61, fill=T3))
    o.append(line(8, 72, 312, 72, LINE, SW2))
    # quadrant 3: a resonance peak
    o.append(_hdr(t, "f_ag_c3", 10, 80, fill=T2))
    o.append(curve([(12, 116), (36, 114), (60, 104), (84, 88), (96, 86), (110, 100), (130, 112), (150, 116)], P, SW))
    o.append(breathe(96, 86, 2.4, P, dur=2.2))
    o.append(t.u(3, x=104, y=96, fill=T, size=9))
    o.append(t.u(4, x=104, y=107, fill=T3, size=6.2))
    o.append(_hdr(t, "f_ag_c3s", 10, 126, fill=T3))
    o.append(line(156, 74, 156, 130, LINE, SW2))
    # quadrant 4: the loss stepping down through levels
    o.append(_hdr(t, "f_ag_c4", 156, 80, fill=T2))
    for i, y in enumerate((91, 102, 113)):
        o.append(line(290, y, 308, y, P if i == 2 else T3, SW2))
        o.append(node(290, y, 1.9, P if i == 2 else T3))
    o.append(path("M290 91L290 102L290 113", T3, SW2, op=0.6))
    o.append(travel("M290 91L290 102L290 113", dur=3.0, r=1.5, fill=P))
    o.append(t.u(5, x=156, y=94, fill=T3, size=6.8))
    o.append(t.u(6, x=156, y=105, fill=T2, size=6.8))
    o.append(t.u(7, x=156, y=116, fill=P, size=6.8))
    o.append(_hdr(t, "f_ag_c4s", 156, 126, fill=T3))
    return svg("0 0 320 134", "".join(o),
               label="Sweep lattice, replication curve, resonance peak and a descending loss")


# --------------------------------------------------------------------- 6 digital
def fig_digital(t):
    o = []
    # both halves get a panel, so neither side reads as the one that is lit
    o.append(panel(2, 8, 104, 142, LINE, SW2, SURF, 5))
    o.append(_hdr(t, "f_dig_b", 8, 13, fill=T3))
    for i, key in enumerate(("f_dig_a1", "f_dig_a2", "f_dig_a3", "f_dig_a4")):
        y = 32 + i * 26
        o.append(ring(11, y, 2.0, T3, SW2))
        o.append(line(14, y, 100, y, LINE, SW2))
        o.append(t.k(key, x=18, y=y + 2.5, fill=T3))
        o.append(travel(f"M14 {f(y)}L100 {y}", dur=2.8, begin=round(i * 0.42, 2), r=1.2, fill=C))
    # the core: a quantum dot that the sources couple into
    o.append(panel(112, 8, 200, 142, LINE, SW2, SURF, 5))
    o.append(_hdr(t, "f_dig_hdr", 122, 17.5, fill=T))
    o.append(breathe(300, 15, 2.0, B, dur=2.0))
    o.append(t.u(0, x=294, y=17.5, fill=B, anchor="end", size=6.5))
    o.append(packet(122, 32, 120, 4.5, 0.5, 150, 16, P, SW))
    o.append(travel("M122 32L242 32", dur=3.0, r=1.3, fill=C))
    o.append(t.k("f_dig_q1", x=136, y=43, fill=T, size=7.3))
    o.append(t.k("f_dig_q2", x=136, y=54, fill=T, size=7.3))
    o.append(t.k("f_dig_q3", x=136, y=64.5, fill=T, size=7.3))
    o.append(breathe(125, 86, 6.5, P, dur=3.2, grow=1.12))
    o.append(t.u(1, x=125, y=88.5, fill=WHITE, anchor="middle", size=6.4))
    o.append(t.k("f_dig_r0", x=137, y=88.5, fill=T, size=7.1))
    for i, (key, y) in enumerate((("f_dig_r1", 104), ("f_dig_r2", 118), ("f_dig_r3", 132))):
        o.append(line(114, y + 4, 306, y + 4, LINE, SW2))
        o.append(node(119, y - 1.5, 1.9, P))
        o.append(t.k(key, x=126, y=y, fill=T if i != 1 else B, size=6.9))
    o.append(t.k("f_dig_r4", x=126, y=146, fill=T3, size=6.2))
    return svg("0 0 320 158", "".join(o),
               label="Four sources coupled into one core, the answers returned as levels")


# ------------------------------------------------------------------- 7 pipelines
def fig_pipelines(t):
    o = []
    o.append(_hdr(t, "f_pip_b", 12, 15, fill=T3))
    o.append(_hdr(t, "f_pip_a", 172, 15, fill=T))
    ys = [32, 49, 66, 83, 100]
    for i, y in enumerate(ys):
        o.append(ring(12, y, 2.0, T3, SW2))
        o.append(line(15, y, 150, 76, LINE, SW2))
        o.append(t.u(i, x=18, y=y + 2.5, fill=T3, size=6.5))
        o.append(travel(f"M15 {f(y)}L150 76", dur=2.6, begin=round(i * 0.38, 2), r=1.3, fill=C))
    # collimator
    o.append(line(150, 62, 150, 90, T3, SW))
    o.append(line(156, 62, 156, 90, T3, SW))
    o.append(arrow(158, 76, 176, 76, P, SW, 3.0))
    o.append(travel("M158 76L176 76", dur=1.4, begin=1.9, r=1.5, fill=P))
    # detector array: the clean table
    for r_ in range(5):
        for c in range(7):
            x, y = 184 + c * 17, 32 + r_ * 17
            o.append(rect(x, y, 13, 11, LINE, SW2, rx=1.5))
    for c in (0, 2, 4, 6):
        o.append(node(190 + c * 17, 37, 2.0, P))
    o.append(line(184, 118, 300, 118, LINE, SW2))
    return svg("0 0 320 128", "".join(o),
               label="Five raw sources collimated into one clean table")


# ------------------------------------------------------------------------ 8 cost
def fig_cost(t):
    o = []
    o.append(_hdr(t, "f_cst_t", 12, 14, fill=T3))
    # before: a tall ladder, every rung costs
    o.append(t.k("f_cst_b", x=22, y=38, fill=T3))
    o.append(t.u(0, x=124, y=38, fill=T3, anchor="end"))
    for i in range(8):
        y = 48 + i * 7
        o.append(line(14, y, 24, y, T3, SW2))
    o.append(line(14, 48, 14, 104, T3, SW2))
    # climbing the tall ladder takes a while
    o.append(travel("M19 104L19 48", dur=3.6, r=1.3, fill=T3))
    o.append(t.k("f_cst_w1", x=30, y=56.5, fill=T, size=6.5))
    o.append(t.k("f_cst_w2", x=30, y=76, fill=T3, size=6.5))
    o.append(t.k("f_cst_bf", x=22, y=108, fill=T3))
    # the saving badge between the two ladders
    o.append(pulse(rect(140, 50, 38, 16, P, SW2, fill="var(--accent-text)", rx=8), dur=2.8))
    o.append(t.u(1, x=159, y=61, fill=BG, anchor="middle"))
    # after: a short ladder, one clean transition
    o.append(t.k("f_cst_a", x=194, y=38, fill=B))
    o.append(t.u(2, x=298, y=38, fill=B, anchor="end"))
    for i in range(3):
        y = 52 + i * 9
        o.append(line(186, y, 196, y, P, SW))
    o.append(line(186, 52, 186, 78, P, SW))
    # the short one takes a moment
    o.append(travel("M191 78L191 52", dur=1.8, r=1.4, fill=P))
    o.append(t.k("f_cst_sav", x=246, y=58.5, fill=B, anchor="middle", size=6.6))
    o.append(rect(196, 72, 76, 14, P, SW2, fill="var(--accent-text)", rx=7))
    o.append(t.k("f_cst_ok", x=234, y=81.5, fill=BG, anchor="middle", size=6.7))
    o.append(t.k("f_cst_q", x=194, y=108, fill=T))
    return svg("0 0 320 132", "".join(o),
               label="A tall costly ladder before, a short one after")


# --------------------------------------------------------------------- 9 hosting
def fig_hosting(t):
    o = []
    o.append(ring(24, 19, 3.0, T3, SW2, dash="1.5 1.5"))
    o.append(t.k("f_hst_b", x=33, y=21.5, fill=T3))
    # the three rows are bound states of one well, with a backup well and a photon
    o.append(path("M10 42V124H40V42", T3, SW))
    # the workload settles into the well
    o.append(travel("M25 42L25 120", dur=3.2, r=1.3, fill=C))
    for i, y in enumerate((66, 93, 120)):
        o.append(line(14, y, 36, y, P if i == 1 else T3, SW2))
        o.append(breathe(40, y, 2.2, C if i == 0 else P if i == 1 else B,
                         dur=2.4, begin=round(i * 0.8, 2)))
    o.append(path("M226 82V94H240V82", T3, SW2, op=0.8))
    o.append(arrow(58, 60, 74, 48, B, SW2, 2.6))
    o.append(t.k("f_hst_r1", x=50, y=60, fill=T))
    o.append(rect(242, 49, 56, 16, C, SW2, fill=C, rx=8, op=0.2))
    o.append(t.u(0, x=270, y=59.5, fill=C, anchor="middle"))
    o.append(t.k("f_hst_r2", x=50, y=87, fill=T))
    o.append(t.k("f_hst_r2v", x=298, y=87, fill=T3, anchor="end"))
    o.append(t.k("f_hst_r3", x=50, y=114, fill=T))
    o.append(t.k("f_hst_r3v", x=298, y=114, fill=B, anchor="end"))
    return svg("0 0 320 132", "".join(o),
               label="A shared server before, a bound state with backup and alerts after")


# -------------------------------------------------------------------- 10 products
def fig_products(t):
    o = []
    # scope: a nucleus
    o.append(t.k("f_prd_t1", x=16, y=18, fill=T3))
    ncx, ncy = 46, 56
    ring_pts = [(ncx + 17 * math.cos(math.radians(a)), ncy + 14 * math.sin(math.radians(a)))
                for a in range(0, 360, 72)]
    for i, (x, y) in enumerate(ring_pts):
        x2, y2 = ring_pts[(i + 1) % len(ring_pts)]
        o.append(line(x, y, x2, y2, LINE, SW2))
        o.append(line(x, y, ncx, ncy, LINE, SW2))
        o.append(ring(x, y, 2.2, T3, SW2))
    # an electron runs round the nucleus
    ring_d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in ring_pts) + "Z"
    o.append(travel(ring_d, dur=4.2, r=1.4, fill=C))
    o.append(node(ncx, ncy, 3.0, P))
    o.append(t.k("f_prd_n1", x=16, y=105, fill=T))
    o.append(t.k("f_prd_s1", x=16, y=116, fill=T3))
    # build: a crystal growing
    o.append(t.k("f_prd_t2", x=118, y=18, fill=T3))
    o.append(honeycomb(124, 34, 4, 3, 11, LINE, T3, missing={(3, 0), (3, 1), (2, 2)}))
    o.append(t.k("f_prd_n2", x=118, y=105, fill=T))
    o.append(t.k("f_prd_s2", x=118, y=116, fill=T3))
    # ship: the finished lattice, one node is yours
    o.append(t.k("f_prd_t3", x=220, y=18, fill=T))
    o.append(honeycomb(226, 34, 4, 3, 11, LINE, T3, accent={(2, 1)}))
    o.append(t.u(0, x=304, y=33.5, fill=BG, anchor="end", size=6.2))
    o.append(t.k("f_prd_ui", x=234, y=90, fill=T, size=7.0))
    o.append(t.k("f_prd_n3", x=220, y=105, fill=T))
    o.append(t.k("f_prd_s3", x=220, y=116, fill=B))
    return svg("0 0 320 128", "".join(o),
               label="A nucleus, a growing crystal and the finished lattice")


# -------------------------------------------------------------------- 11 security
def fig_security(t):
    o = []
    o.append(_hdr(t, "f_sec_b", 14, 16, fill=T3))
    o.append(_hdr(t, "f_sec_a", 178, 16, fill=T))
    o.append(lattice(20, 30, 6, 4, 22, 17, LINE, T3,
                     missing={(1, 1), (4, 0), (2, 3), (5, 2)}))
    o.append(lattice(184, 30, 6, 4, 22, 17, LINE, T3,
                     accent={(1, 1), (4, 0), (2, 3), (5, 2)}))
    # each gap is closed on the far side
    for i, (c, r_) in enumerate(((1, 1), (4, 0), (2, 3), (5, 2))):
        o.append(travel(f"M{f(20 + c * 22)} {f(30 + r_ * 17)}"
                        f"L{f(184 + c * 22)} {f(30 + r_ * 17)}",
                        dur=3.4, begin=round(i * 0.25, 2), r=1.3, fill=C))
    # the written report: three ruled lines
    for i, y in enumerate((96, 101, 106)):
        o.append(line(184 + i * 4, y, 232 - i * 6, y, P if i == 0 else T3, SW2))
    o.append(t.k("f_sec_ft", x=14, y=118, fill=T3))
    return svg("0 0 320 128", "".join(o),
               label="A lattice with four vacancies before, sealed after")



# ------------------------------------------------------------- case figures
# Three small figures for the proof section, which had none: one per case, each
# carrying the number the case is about instead of leaving it in a paragraph.

def fig_case_cost(t):
    o = []
    # before: the whole monthly bill
    o.append(t.k("cc_b", x=12, y=30, fill=T3, size=10))
    o.append(rect(50, 20, 170, 13, T3, SW2, rx=3))
    o.append(t.k("cc_bv", x=228, y=30, fill=T3, size=10))
    o.append(travel("M50 26.5L220 26.5", dur=4.4, r=1.3, fill=T3))
    # after: a sliver of it
    o.append(t.k("cc_a", x=12, y=68, fill=T, size=10))
    o.append(rect(50, 58, 5, 13, P, SW2, rx=2, fill="var(--accent-text)"))
    o.append(t.k("cc_av", x=63, y=68, fill=P, size=10))
    o.append(travel("M50 64.5L55 64.5", dur=1.1, r=1.3, fill=P))
    return svg("0 0 320 84", "".join(o),
               label="A long bar for the old monthly bill, a very short one after")


def fig_case_docs(t):
    o = []
    o.append(t.k("cd_in", x=14, y=14, fill=T3, size=10))
    for i, x in enumerate((14, 42, 70, 98)):
        y = 22 if i % 2 == 0 else 32
        o.append(rect(x, y, 22, 28, T3, SW2, rx=2))
        o.append(line(x + 4, y + 9, x + 18, y + 9, T3, SW2, op=0.7))
        o.append(line(x + 4, y + 15, x + 14, y + 15, T3, SW2, op=0.7))
        o.append(travel(f"M{f(x + 11)} {f(y + 14)}L152 44", dur=2.6,
                        begin=round(i * 0.5, 2), r=1.2, fill=C))
    o.append(arrow(128, 44, 146, 44, P, SW2, 2.6))
    o.append(t.k("cd_out", x=152, y=14, fill=T, size=10))
    o.append(panel(152, 22, 152, 50, LINE, SW2, SURF, 4))
    for i, y in enumerate((34, 46, 58)):
        o.append(line(160, y, 296, y, LINE, SW2))
        o.append(node(160, y, 1.6, P if i == 0 else T3))
    o.append(t.k("cd_ok", x=296, y=90, fill=T3, anchor="end", size=10))
    return svg("0 0 320 94", "".join(o),
               label="Four documents read and posted into one ledger")


def fig_case_triage(t):
    o = []
    o.append(t.k("ct_in", x=14, y=14, fill=T3, size=10))
    missing = {(4, 0), (2, 2), (5, 1)}
    accent = {(c, r_) for r_ in range(3) for c in range(6)} - missing
    o.append(lattice(18, 24, 6, 3, 22, 18, LINE, T3, missing=missing, accent=accent))
    o.append(t.k("ct_out", x=196, y=14, fill=T, size=10))
    o.append(line(134, 42, 240, 42, T3, SW, dash="3 4", op=0.55))
    o.append(ring(250, 40, 8, P, SW))
    o.append(node(250, 40, 2.6, P))
    o.append(t.k("ct_human", x=250, y=64, fill=T3, anchor="middle", size=10))
    for i, (c, r_) in enumerate(sorted(missing)):
        o.append(travel(f"M{f(18 + c * 22)} {f(24 + r_ * 18)}L242 40",
                        dur=2.8, begin=round(i * 0.8, 2), r=1.2, fill=C))
    o.append(t.k("ct_ok", x=14, y=90, fill=T3, size=10))
    return svg("0 0 320 94", "".join(o),
               label="A lattice of tickets, most closed in place, three handed to a person")


# -------------------------------------------------------------- faq figures
# Six answers carried a wall of text. Each one now has a diagram that shows the
# structure of the answer, using the same vocabulary as the service figures.

def fig_faq_call(t):
    """A call comes in, splits into three steps, and ends in a booked slot."""
    o = []
    o.append(ring(44, 68, 7, P, SW))
    o.append(node(44, 68, 2.4, P))
    o.append(t.k("fc_call", x=44, y=46, fill=T, anchor="middle", size=10))
    for i, y in enumerate((34, 68, 102)):
        o.append(line(52, 68, 202, y, LINE, SW))
        o.append(ring(210, y, 6, T3, SW))
        o.append(node(210, y, 2.0, C))
        o.append(travel(f"M52 68L202 {f(y)}", dur=2.6, begin=round(i * 0.4, 2), r=1.4, fill=C))
        o.append(t.k(f"fc_n{i + 1}", x=226, y=f(y + 4), fill=T2, size=10))
        o.append(line(330, y, 360, 68, LINE, SW))
        o.append(travel(f"M330 {f(y)}L360 68", dur=1.8, begin=round(0.7 + i * 0.4, 2), r=1.3, fill=P))
    o.append(rect(360, 46, 144, 44, P, SW2, rx=6, fill=SURF))
    o.append(path("M376 68l6 6 12-12", P, SW2))
    o.append(t.k("fc_booked", x=402, y=72, fill=T, size=10))
    o.append(t.k("fc_sms", x=14, y=128, fill=T3, size=9))
    return svg("0 0 520 136", "".join(o),
               label="A call splitting into three steps and ending in a booked slot")


def fig_faq_who(t):
    """Five kinds of small business, and one idea that has no systems yet."""
    o = []
    xs = (24, 104, 184, 264, 344, 424)
    counts = (3, 5, 4, 6, 8, 1)
    for i, x in enumerate(xs):
        last = i == 5
        if last:
            o.append(ring(x + 36, 48, 22, P, SW, dash="3 4"))
            o.append(pulse(node(x + 36, 48, 2.6, P), dur=2.8, values="1;0.45;1"))
        else:
            o.append(rect(x, 22, 72, 52, LINE, SW2, rx=6, fill=SURF))
            for j in range(counts[i]):
                o.append(node(x + 16 + (j % 3) * 20, 34 + (j // 3) * 16,
                              2.0, C if j % 2 == 0 else T3))
        o.append(t.k(f"fw_l{i + 1}", x=x + 36, y=96,
                     fill=T if last else T2, anchor="middle", size=9.5))
    return svg("0 0 520 108", "".join(o),
               label="Five kinds of small business, and one idea with no systems yet")


def fig_faq_time(t):
    """Three packets of increasing length on one time axis."""
    o = []
    o.append(line(14, 86, 506, 86, LINE, SW))
    for x in (14, 126, 238, 350, 462):
        o.append(line(x, 82, x, 90, LINE, SW))
    for y, w, key in ((26, 60, "ft_1"), (50, 190, "ft_2"), (74, 300, "ft_3")):
        o.append(packet(14, y, w, 7, 0.42, w / 2, w / 5, P, SW))
        o.append(t.k(key, x=14 + w + 12, y=y + 4, fill=T2, size=10))
        o.append(travel(f"M14 {f(y)}L{f(14 + w)} {f(y)}", dur=round(w / 60, 2), r=1.4, fill=P))
    return svg("0 0 520 100", "".join(o),
               label="Three wave packets of increasing length on one time axis")


def fig_faq_pay(t):
    """Three ways to settle: a fixed block, or a share that grows."""
    o = []
    for i, (key, y, dim) in enumerate((("fp_1", 20, False), ("fp_2", 52, False), ("fp_3", 84, True))):
        op = 0.55 if dim else 1.0
        o.append(rect(14, y, 492, 26, LINE, SW2, rx=6, fill=SURF, op=op))
        o.append(t.k(key, x=30, y=y + 17, fill=T3 if dim else T2, size=10))
        if i == 0:
            o.append(rect(300, y + 8, 70, 10, P, SW2, rx=2, fill="var(--accent-text)", op=op))
        else:
            o.append(curve([(300, y + 19), (360, y + 17), (430, y + 13), (490, y + 7)], P, SW2, op=op))
            o.append(travel(f"M300 {f(y + 19)}L490 {f(y + 7)}", dur=2.4, r=1.3,
                            fill=T3 if dim else P))
    return svg("0 0 520 112", "".join(o),
               label="Three ways to settle: a fixed block, or a share that grows")


def fig_faq_gdpr(t):
    """Your data inside a closed boundary, with one documented line out."""
    o = []
    o.append(rect(14, 20, 300, 76, P, SW2, rx=8, fill=SURF))
    o.append(t.k("fg_in", x=30, y=42, fill=T, size=10))
    pts = ((60, 70), (110, 62), (160, 74), (210, 64), (260, 72))
    for i, (cx, cy) in enumerate(pts):
        o.append(node(cx, cy, 2.4, C if i % 2 == 0 else T3))
        if i:
            o.append(line(pts[i - 1][0], pts[i - 1][1], cx, cy, LINE, SW))
    o.append(line(314, 58, 384, 58, T3, SW, dash="3 4"))
    o.append(travel("M314 58L384 58", dur=2.6, r=1.4, fill=P))
    o.append(ring(396, 58, 7, T3, SW))
    o.append(node(396, 58, 2.2, T3))
    o.append(t.k("fg_out", x=400, y=38, fill=T2, anchor="middle", size=9.5))
    o.append(t.k("fg_note", x=14, y=114, fill=T3, size=9))
    return svg("0 0 520 124", "".join(o),
               label="Your data inside a closed boundary, with one documented line out")


def fig_faq_ai(t):
    """Two legal duties, each with its tick."""
    o = []
    for k1, k2, y in (("fa_a1", "fa_a2", 20), ("fa_b1", "fa_b2", 58)):
        o.append(rect(14, y, 492, 30, LINE, SW2, rx=6, fill=SURF))
        o.append(pulse(rect(28, y + 8, 14, 14, P, SW2, rx=3, fill="var(--accent-text)"),
                       dur=3.0, begin=0.0 if y < 40 else 1.2, values="1;0.6;1"))
        o.append(path(f"M32 {f(y + 15)}l3 3 6-6", BG, SW2))
        o.append(t.k(k1, x=54, y=y + 19, fill=T, size=10))
        o.append(t.k(k2, x=250, y=y + 19, fill=T2, size=10))
    return svg("0 0 520 100", "".join(o),
               label="Two legal duties, each with a tick")

FIGS = {
    "v3_missed-call": fig_missed,
    "v3_local": fig_local,
    "v3_marketing": fig_marketing,
    "v3_workflow": fig_workflow,
    "v3_agents": fig_agents,
    "v3_digital": fig_digital,
    "v3_pipelines": fig_pipelines,
    "v3_cost": fig_cost,
    "v3_hosting": fig_hosting,
    "v3_products": fig_products,
    "v3_security": fig_security,
    "case-cost": fig_case_cost,
    "case-docs": fig_case_docs,
    "case-triage": fig_case_triage,
    "faq-call": fig_faq_call,
    "faq-who": fig_faq_who,
    "faq-time": fig_faq_time,
    "faq-pay": fig_faq_pay,
    "faq-gdpr": fig_faq_gdpr,
    "faq-ai": fig_faq_ai,
}


# The figures render about 350px wide inside a card, so a 6.5-unit label comes
# out at 6.5 CSS pixels. Nothing below this floor is readable there.
import qmotifs as _qm  # noqa: E402

_qm.MIN_FONT = 8.0
