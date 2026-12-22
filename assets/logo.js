/* BasedNode mark: the cloud changes orbital state 1s -> 2s -> 3s and boomerangs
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

  function radius(u, s) {
    if (s <= 1) return 7 + 6 * Math.pow(u, 0.9);
    if (s <= 2) return u < 0.35 ? 7 + (u / 0.35) * 3 : 14.5 + ((u - 0.35) / 0.65) * 6.5;
    if (u < 0.22) return 7 + (u / 0.22) * 2.5;
    if (u < 0.55) return 12 + ((u - 0.22) / 0.33) * 2.5;
    return 17.5 + ((u - 0.55) / 0.45) * 3.4;
  }

  var PERIOD = 9000;       // ms for 1s -> 3s -> 1s
  var STAGGER = 0.045;     // phase lag by rank, keeps the shells from moving as one block
  var t0 = null, last = 0, raf = 0;

  function frame(now) {
    raf = requestAnimationFrame(frame);
    if (now - last < 28) return;      // ~35 fps is plenty for 108 dots
    last = now;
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
        d.el.setAttribute("cx", (32 + r * d.cx).toFixed(1));
        d.el.setAttribute("cy", (32 + r * d.cy).toFixed(1));
      }
    }
  }

  function start() { if (!raf) { last = 0; raf = requestAnimationFrame(frame); } }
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
