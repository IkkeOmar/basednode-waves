"""BasedNode mark: the original atom (cloud + shell + hub + three sats), restyled
with gradients and an s-orbital reshape of the cloud: the dots move 1s -> 2s -> 3s
and boomerang back.  Run:  python3 tools/logo_orbital.py
"""
import math
import os
import random
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 54


def make_dots(n=N, seed=11):
    rnd = random.Random(seed)
    d = []
    for i in range(n):
        u = (i + 0.5) / n
        a = i * 2.39996 + rnd.uniform(-0.18, 0.18)
        d.append((a, u, 0.5 + 0.65 * rnd.random(), 0.26 + 0.55 * rnd.random()))
    rnd.shuffle(d)
    return d


DOTS = make_dots()


def rad(u, s):
    """Radius (0..24) of a dot with normalised rank u at orbital state s in [0, 2].

    Hub covers r < 6.5, so 1s is a compact 7..13 cloud, 2s is 7..10 plus 14.5..21
    (one node), 3s is 7..9.5, 12..14.5, 17.5..21 (two nodes)."""
    if s <= 1:
        return 7 + 6 * (u ** 0.9)
    if s <= 2:
        return 7 + (u / 0.35) * 3 if u < 0.35 else 14.5 + ((u - 0.35) / 0.65) * 6.5
    if u < 0.22:
        return 7 + (u / 0.22) * 2.5
    if u < 0.55:
        return 12 + ((u - 0.22) / 0.33) * 2.5
    return 17.5 + ((u - 0.55) / 0.45) * 3.4


DEFS = ('<defs>'
        '<linearGradient id="bnLg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#7c5cfc"/><stop offset="1" stop-color="#38bdf8"/></linearGradient>'
        '<radialGradient id="bnHub" cx="0.36" cy="0.32" r="0.78">'
        '<stop offset="0" stop-color="#c4b5fd"/><stop offset="0.55" stop-color="#8b6dff"/>'
        '<stop offset="1" stop-color="#6d4bf5"/></radialGradient>'
        '<radialGradient id="bnCloud" gradientUnits="userSpaceOnUse" cx="32" cy="32" r="22">'
        '<stop offset="0" stop-color="#b9a4ff"/><stop offset="0.55" stop-color="#7c5cfc"/>'
        '<stop offset="1" stop-color="#38bdf8"/></radialGradient>'
        '</defs>')


def cloud(state=0):
    out = []
    for a, u, sz, op in DOTS:
        r = rad(u, state)
        x = 32 + r * math.cos(a)
        y = 32 + r * math.sin(a)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{sz:.2f}" data-a="{a:.3f}" '
                   f'data-u="{u:.4f}" style="--o:{op:.2f}"/>')
    return "".join(out)


def mark():
    return ('<svg class="logo__mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
            + DEFS +
            f'<g class="logo__cloud">{cloud(0)}</g>'
            '<circle class="logo__shell" cx="32" cy="32" r="24"/>'
            '<g class="logo__links"><path d="M32 25.2L32 11.9"/><path d="M37.9 35.4L49.4 42"/>'
            '<path d="M26.1 35.4L14.6 42"/></g>'
            '<g class="logo__sats"><circle class="logo__sat" cx="32" cy="8" r="3.6"/>'
            '<circle class="logo__sat" cx="52.8" cy="44" r="3.6"/>'
            '<circle class="logo__sat" cx="11.2" cy="44" r="3.6"/></g>'
            '<circle class="logo__halo" cx="32" cy="32" r="11"/>'
            '<circle class="logo__hub" cx="32" cy="32" r="6.5"/></svg>')


LOGO_JS = r"""/* BasedNode mark: the cloud changes orbital state 1s -> 2s -> 3s and boomerangs
   back (no loop seam).  Every dot keeps its angle and moves radially. */
(function () {
  var svgs = document.querySelectorAll("svg.logo__mark");
  if (!svgs.length) return;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
  var marks = [];
  for (var i = 0; i < svgs.length; i++) {
    var cs = svgs[i].querySelectorAll(".logo__cloud circle");
    var dots = [];
    for (var j = 0; j < cs.length; j++) {
      var a = parseFloat(cs[j].getAttribute("data-a"));
      var u = parseFloat(cs[j].getAttribute("data-u"));
      if (isNaN(a) || isNaN(u)) { dots = null; break; }
      dots.push({ el: cs[j], a: a, u: u, cy: Math.sin(a), cx: Math.cos(a) });
    }
    if (dots) marks.push(dots);
  }
  if (!marks.length) return;

  function r1(u) { return 7 + 6 * Math.pow(u, 0.9); }
  function r2(u) { return u < 0.35 ? 7 + (u / 0.35) * 3 : 14.5 + ((u - 0.35) / 0.65) * 6.5; }
  function r3(u) {
    if (u < 0.22) return 7 + (u / 0.22) * 2.5;
    if (u < 0.55) return 12 + ((u - 0.22) / 0.33) * 2.5;
    return 17.5 + ((u - 0.55) / 0.45) * 3.4;
  }
  function ss(t) { return t * t * (3 - 2 * t); }   /* smoothstep: zero slope where two shells meet */

  function radius(u, s) {
    if (s <= 1) return r1(u) + (r2(u) - r1(u)) * ss(s);
    return r2(u) + (r3(u) - r2(u)) * ss(s - 1);
  }

  var PERIOD = 9000;       // ms for 1s -> 3s -> 1s
  var STAGGER = 0.018;     // phase lag by rank, keeps the shells from moving as one block
  var t0 = null, raf = 0;

  function frame(now) {
    raf = requestAnimationFrame(frame);
    if (t0 === null) t0 = now;
    var p = ((now - t0) % PERIOD) / PERIOD;
    for (var m = 0; m < marks.length; m++) {
      var dots = marks[m];
      for (var k = 0; k < dots.length; k++) {
        var d = dots[k];
        var q = p - (d.u - 0.5) * STAGGER;
        q -= Math.floor(q);
        var s = 1 - Math.cos(2 * Math.PI * q);        // 0 -> 2 -> 0, eased at both ends
        var r = radius(d.u, s);
        d.el.setAttribute("cx", (32 + r * d.cx).toFixed(2));
        d.el.setAttribute("cy", (32 + r * d.cy).toFixed(2));
      }
    }
  }

  function start() { if (!raf) { raf = requestAnimationFrame(frame); } }
  function stop() { if (raf) { cancelAnimationFrame(raf); raf = 0; } }

  if (reduce && reduce.matches) return;               // hold the 1s frame
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) stop(); else if (!(reduce && reduce.matches)) start();
  });
  if (reduce && reduce.addEventListener) {
    reduce.addEventListener("change", function () { if (reduce.matches) stop(); else start(); });
  }
  start();
})();
"""


def run():
    svg = mark()
    for fn in sorted(os.listdir(BASE)):
        if not fn.endswith(".html"):
            continue
        p = os.path.join(BASE, fn)
        h = open(p, encoding="utf-8").read()
        seen = [0]

        def repl(m):
            seen[0] += 1
            # gradient ids must be unique per document: only the first mark defines them
            return svg if seen[0] == 1 else svg.replace(DEFS, "")

        new, n = re.subn(r'<svg class="logo__mark"[^>]*>.*?</svg>', repl, h, flags=re.S)
        if 'assets/logo.js' not in new:
            new = new.replace("</body>", '  <script src="assets/logo.js" defer></script>\n</body>', 1)
        if new != h:
            open(p, "w", encoding="utf-8").write(new)
        print(fn, "marks:", n)
    open(os.path.join(BASE, "assets", "logo.js"), "w", encoding="utf-8").write(LOGO_JS)
    print("logo.js written")


if __name__ == "__main__":
    run()
