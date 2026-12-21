"""Quantum / nano motif library for the BasedNode redesign.

Every motif returns an SVG fragment drawn in absolute viewBox coordinates, so a
figure is assembled by concatenating fragments. Rules that hold everywhere:

  * thin strokes only (1.1 for structure, 0.8 for guides), round caps and joins
  * no fills except small nodes, no gradients, no glows
  * colour comes from the theme tokens, never a hardcoded hex
  * "before" state is drawn in the muted text colour, "after" in the accent
"""
import math
import re

P = "var(--accent)"        # purple, the after state
C = "var(--c-g2)"          # cyan, the second accent
B = "var(--c-g3)"          # indigo, the third
T = "var(--text)"
T2 = "var(--text-2)"
T3 = "var(--text-3)"
LINE = "var(--line)"
SURF = "var(--surface)"
BG = "var(--bg)"
WHITE = "#ffffff"

SW = 1.1
SW2 = 0.8


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def node(cx, cy, r=2.0, fill=P, op=1.0):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" fill-opacity="{op}"/>'


def ring(cx, cy, r=2.0, stroke=T3, sw=SW, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="none" stroke="{stroke}"'
            f' stroke-width="{sw}" stroke-opacity="{op}"{d}/>')


def line(x1, y1, x2, y2, stroke=T3, sw=SW, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}"'
            f' stroke-width="{sw}" stroke-linecap="round" stroke-opacity="{op}"{d}/>')


def path(d, stroke=T3, sw=SW, fill="none", op=1.0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
            f' stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{op}"{da}/>')


def rect(x, y, w, h, stroke=LINE, sw=SW2, fill="none", rx=3, op=1.0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}"'
            f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op}"{da}/>')


def arrow(x1, y1, x2, y2, stroke=P, sw=SW, head=3.0, op=1.0):
    a = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - head * math.cos(a), y2 - head * math.sin(a)
    l = (hx + head * 0.55 * math.cos(a + math.pi / 2), hy + head * 0.55 * math.sin(a + math.pi / 2))
    r = (hx + head * 0.55 * math.cos(a - math.pi / 2), hy + head * 0.55 * math.sin(a - math.pi / 2))
    return (line(x1, y1, x2, y2, stroke, sw, op=op) +
            path(f"M{f(l[0])} {f(l[1])}L{f(x2)} {f(y2)}L{f(r[0])} {f(r[1])}", stroke, sw, op=op))


def wave(x0, y0, w, amp, k, phase=0.0, stroke=T3, sw=SW, env=None, op=1.0, steps=None):
    """Sine wave centred on y0. env=(centre, sigma) applies a gaussian envelope."""
    n = steps or max(24, int(w / 1.6))
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + w * t
        a = amp
        if env:
            a *= math.exp(-((x - env[0]) ** 2) / (2 * env[1] ** 2))
        y = y0 + a * math.sin(k * (x - x0) + phase)
        pts.append(f"{f(x)} {f(y)}")
    return path("M" + "L".join(pts), stroke, sw, op=op)


def packet(x0, y0, w, amp, k, cx, sigma, stroke=P, sw=SW, op=1.0):
    return wave(x0, y0, w, amp, k, 0.0, stroke, sw, env=(cx, sigma), op=op)


def barrier(x, y, w, h, stroke=T3, sw=SW, hatch=True, op=1.0):
    out = [rect(x, y, w, h, stroke, sw, rx=1.5, op=op)]
    if hatch:
        n = max(2, int(h / 5))
        for i in range(1, n):
            yy = y + h * i / n
            out.append(line(x + 1.5, yy, x + w - 1.5, yy, stroke, SW2, op=op * 0.55))
    return "".join(out)


def levels(x0, x1, ys, stroke=T3, sw=SW, op=1.0, dash=None):
    return "".join(line(x0, y, x1, y, stroke, sw, op=op, dash=dash) for y in ys)


def lattice(x0, y0, cols, rows, dx, dy, bond=LINE, node_stroke=T3, missing=(), accent=(),
            r=1.7, sw=SW2):
    """Square lattice. missing = {(c, r)} drawn as dashed vacancies, accent = {(c, r)} filled."""
    out = []
    for r_ in range(rows):
        for c in range(cols):
            x, y = x0 + c * dx, y0 + r_ * dy
            if c < cols - 1:
                out.append(line(x, y, x + dx, y, bond, sw))
            if r_ < rows - 1:
                out.append(line(x, y, x, y + dy, bond, sw))
    for r_ in range(rows):
        for c in range(cols):
            x, y = x0 + c * dx, y0 + r_ * dy
            key = (c, r_)
            if key in missing:
                out.append(ring(x, y, r + 0.5, node_stroke, SW2, dash="1.6 1.6"))
            elif key in accent:
                out.append(node(x, y, r + 0.4, P))
            else:
                out.append(ring(x, y, r, node_stroke, SW2))
    return "".join(out)


def honeycomb(x0, y0, cols, rows, a, bond=LINE, node_stroke=T3, missing=(), accent=(), r=1.6):
    """Graphene-style honeycomb: hexagons of side a, drawn as bonds between nodes."""
    out = []
    pts = {}
    for r_ in range(rows):
        for c in range(cols):
            cx = x0 + c * a * 1.732 + (a * 0.866 if r_ % 2 else 0)
            cy = y0 + r_ * a * 1.5
            pts[(c, r_)] = (cx, cy)
    for (c, r_), (x, y) in pts.items():
        for dc, dr in ((1, 0), (0, 1), (1, 1) if r_ % 2 == 0 else (-1, 1)):
            k = (c + dc, r_ + dr)
            if k in pts:
                x2, y2 = pts[k]
                out.append(line(x, y, x2, y2, bond, SW2))
    for key, (x, y) in pts.items():
        if key in missing:
            out.append(ring(x, y, r + 0.5, node_stroke, SW2, dash="1.6 1.6"))
        elif key in accent:
            out.append(node(x, y, r + 0.4, P))
        else:
            out.append(ring(x, y, r, node_stroke, SW2))
    return "".join(out)


def fringes(x, y, w, h, values, colour=P, dim=T3, gap=1.2, sw=2.0):
    """Interference pattern: one vertical bar per value (0..1)."""
    n = len(values)
    step = w / n
    out = []
    for i, v in enumerate(values):
        bh = max(0.6, h * v)
        cx = x + step * (i + 0.5)
        col = colour if v > 0.55 else dim
        out.append(line(cx, y + h, cx, y + h - bh, col, sw, op=0.95 if v > 0.55 else 0.7))
    return "".join(out)


def curve(pts, stroke=P, sw=1.3, op=1.0):
    """Smooth curve through points (Catmull-Rom to cubic Bezier)."""
    if len(pts) < 3:
        return path("M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts), stroke, sw, op=op)
    d = [f"M{f(pts[0][0])} {f(pts[0][1])}"]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}")
    return path("".join(d), stroke, sw, op=op)


def well(x, y, w, h, states=(), stroke=T3, sw=SW):
    """Potential well: a U with bound-state lines inside."""
    d = (f"M{f(x)} {f(y)}V{f(y + h)}H{f(x + w)}V{f(y)}")
    out = [path(d, stroke, sw)]
    for i, s in enumerate(states):
        yy = y + h - (i + 1) * (h / (len(states) + 1))
        out.append(line(x + 3, yy, x + w - 3, yy, P if s else T3, SW2))
    return "".join(out)


def orbital(cx, cy, rx, ry, rot=0.0, stroke=T3, sw=SW, dash=None, op=1.0):
    return (f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="none"'
            f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op}"'
            f' transform="rotate({f(rot)} {f(cx)} {f(cy)})"'
            + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")


def chain(x0, y0, xs, ys=None, bond=LINE, node_stroke=T3, accent=(), sw=SW2, r=1.7):
    """A chain of nodes joined by bonds; accent = indices drawn filled."""
    ys = ys or [y0] * len(xs)
    out = []
    for i in range(len(xs) - 1):
        out.append(line(xs[i], ys[i], xs[i + 1], ys[i + 1], bond, sw))
    for i, (x, y) in enumerate(zip(xs, ys)):
        out.append(node(x, y, r + 0.4, P) if i in accent else ring(x, y, r, node_stroke, SW2))
    return "".join(out)


_TEXT_ATTRS = ("x", "y", "font-size", "font-weight", "text-anchor", "class", "fill", "data-i18n")


MIN_FONT = 0.0  # a figure module raises this so its labels stay readable at card size


def retext(tag, x=None, y=None, size=None, fill=None, anchor=None, weight=None, cls=None,
           extra=None):
    """Re-emit a retained <text> element at new coordinates, keeping its i18n key."""
    head = tag.split(">", 1)[0]
    attrs = dict(re.findall(r'([a-zA-Z0-9_-]+)="([^"]*)"', head))
    if MIN_FONT and "font-size" in attrs:
        try:
            attrs["font-size"] = f(max(float(attrs["font-size"]), MIN_FONT))
        except ValueError:
            pass
    inner = re.sub(r"^<text\b[^>]*>", "", tag, flags=re.S)
    inner = re.sub(r"</text>\s*$", "", inner, flags=re.S).strip()
    if x is not None:
        attrs["x"] = f(x)
    if y is not None:
        attrs["y"] = f(y)
    if size is not None:
        attrs["font-size"] = f(size)
    if fill is not None:
        attrs["fill"] = fill
    if anchor is not None:
        attrs["text-anchor"] = anchor
    if weight is not None:
        attrs["font-weight"] = str(weight)
    if cls is not None:
        attrs["class"] = cls
    if extra:
        attrs.update(extra)
    if MIN_FONT and "font-size" in attrs:
        try:
            attrs["font-size"] = f(max(float(attrs["font-size"]), MIN_FONT))
        except ValueError:
            pass
    ordered = [k for k in _TEXT_ATTRS if k in attrs] + [k for k in attrs if k not in _TEXT_ATTRS]
    out = " ".join(f'{k}="{attrs[k]}"' for k in ordered)
    return f"<text {out}>{inner}</text>"


def svg(viewbox, body, cls="sfig", label=None, extra=""):
    aria = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true" focusable="false"'
    return f'<svg class="{cls}" viewBox="{viewbox}"{aria}{extra}>{body}</svg>'


def panel(x, y, w, h, stroke=LINE, sw=SW2, fill=SURF, rx=4):
    return rect(x, y, w, h, stroke, sw, fill=fill, rx=rx)
