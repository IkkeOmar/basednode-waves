/**
 * quantum-artifacts.js
 * Two interaction pieces ported from the standalone artifact files:
 *   [data-quantum-divider]  Gaussian packet against a glass barrier, click to launch
 *   [data-quantum-ring]     Aharonov-Bohm ring, the pointer tunes the enclosed flux
 * Both draw one static frame and stop under prefers-reduced-motion, pause when
 * scrolled out of view, and follow the global pause control in quantum-ui.js.
 */
(function (global) {
  'use strict';

  var instances = [];
  var globalPaused = false;

  function reduced() {
    return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function observe(el, state, start, stop) {
    if (!('IntersectionObserver' in global)) return;
    new IntersectionObserver(function (entries) {
      state.visible = entries[0].isIntersecting;
      if (state.visible) start(); else stop();
    }, { threshold: 0.01 }).observe(el);
  }

  // ------------------------------------------------------------ tunneling band
  function mountTunneling(wrap) {
    var canvas = wrap.querySelector('canvas');
    if (!canvas) return null;
    var ctx = canvas.getContext('2d');
    var w = 0, h = 0, raf = null, t0 = performance.now();
    var packets = [{ x: 0.08, t: 0 }];
    var state = { visible: true, paused: false };

    function resize() {
      var rect = wrap.getBoundingClientRect();
      var dpr = Math.min(global.devicePixelRatio || 1, 2);
      w = Math.max(1, Math.floor(rect.width * dpr));
      h = Math.max(1, Math.floor(rect.height * dpr));
      canvas.width = w;
      canvas.height = h;
    }

    wrap.addEventListener('click', function (e) {
      var rect = wrap.getBoundingClientRect();
      var u = Math.max(0.02, Math.min(0.42, (e.clientX - rect.left) / rect.width));
      packets.push({ x: u, t: (performance.now() - t0) * 0.001 });
      if (packets.length > 5) packets.shift();
      if (reduced()) draw((performance.now() - t0) * 0.001);
    });
    global.addEventListener('resize', resize, { passive: true });

    function draw(t) {
      ctx.clearRect(0, 0, w, h);
      var midY = h * 0.5, bx = w * 0.52, bw = Math.max(14, w * 0.032), bh = h * 0.78;

      ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, midY);
      ctx.lineTo(w, midY);
      ctx.stroke();

      ctx.fillStyle = 'rgba(124, 92, 252, 0.14)';
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.4)';
      ctx.fillRect(bx - bw * 0.5, midY - bh * 0.5, bw, bh);
      ctx.strokeRect(bx - bw * 0.5, midY - bh * 0.5, bw, bh);

      var samples = 260;
      ctx.beginPath();
      for (var i = 0; i <= samples; i++) {
        var u = i / samples, x = u * w, yVal = 0;
        for (var p = 0; p < packets.length; p++) {
          var pk = packets[p], age = t - pk.t, center = pk.x + age * 0.22, sigma = 0.052;
          if (u < 0.504) {
            var inc = Math.exp(-Math.pow((u - center) / sigma, 2)) * Math.cos(95 * (u - center));
            var refC = 1.008 - center;
            var ref = center > 0.48
              ? 0.58 * Math.exp(-Math.pow((u - refC) / sigma, 2)) * Math.cos(95 * (u - refC))
              : 0;
            yVal += inc + ref;
          } else if (u <= 0.536) {
            var ev = Math.exp(-30 * (u - 0.504));
            var incAtB = Math.exp(-Math.pow((0.504 - center) / sigma, 2));
            yVal += incAtB * ev * Math.cos(40 * (u - center));
          } else {
            yVal += 0.4 * Math.exp(-Math.pow((u - center) / (sigma * 1.15), 2)) * Math.cos(95 * (u - center));
          }
        }
        var y = midY + yVal * h * 0.3;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }

      var grad = ctx.createLinearGradient(0, 0, w, 0);
      grad.addColorStop(0, 'rgba(56, 189, 248, 0.9)');
      grad.addColorStop(0.52, 'rgba(124, 92, 252, 0.95)');
      grad.addColorStop(1, 'rgba(56, 189, 248, 0.72)');
      ctx.strokeStyle = grad;
      ctx.lineWidth = Math.max(1.8, w * 0.0022);
      ctx.stroke();
    }

    function frame(now) {
      var t = (now - t0) * 0.001;
      draw(t);
      if (t - packets[packets.length - 1].t > 4.6) {
        packets.push({ x: 0.06, t: t });
        if (packets.length > 4) packets.shift();
      }
      raf = requestAnimationFrame(frame);
    }

    function start() { if (!raf && !state.paused && state.visible && !reduced()) raf = requestAnimationFrame(frame); }
    function stop() { if (raf) { cancelAnimationFrame(raf); raf = null; } }

    resize();
    draw(0);
    observe(wrap, state, start, stop);

    var inst = {
      pause: function () { state.paused = true; stop(); },
      resume: function () { state.paused = false; start(); }
    };
    instances.push(inst);
    if (globalPaused) inst.pause(); else start();
    return inst;
  }

  // ------------------------------------------------------------ ring card
  function mountRing(card) {
    var canvas = card.querySelector('canvas');
    var readout = card.querySelector('[data-ring-readout]');
    if (!canvas) return null;
    var ctx = canvas.getContext('2d');
    var purple = [124, 92, 252], cyan = [56, 189, 248];
    var w = 0, h = 0, raf = null, t0 = performance.now();
    var pointer = { x: 0.5, active: false };
    var state = { visible: true, paused: false };

    function resize() {
      var rect = card.getBoundingClientRect();
      var dpr = Math.min(global.devicePixelRatio || 1, 2);
      w = Math.max(1, Math.floor(rect.width * dpr));
      h = Math.max(1, Math.floor(rect.height * dpr));
      canvas.width = w;
      canvas.height = h;
    }

    function onMove(e) {
      var rect = card.getBoundingClientRect();
      pointer.x = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
      pointer.active = true;
      if (reduced()) draw((performance.now() - t0) * 0.001);
    }
    function onLeave() { pointer.active = false; }

    card.addEventListener('pointermove', onMove);
    card.addEventListener('pointerleave', onLeave);
    global.addEventListener('resize', resize, { passive: true });

    function draw(t) {
      ctx.clearRect(0, 0, w, h);
      var cx = w * 0.5, cy = h * 0.52, r = Math.min(w, h) * 0.28;
      // Idle sweep stays within about a fifth of a flux quantum so the ring and
      // its exit node never fade out; the pointer still tunes the full range.
      var flux = pointer.active ? (pointer.x - 0.5) * 4 * Math.PI : Math.sin(t * 0.45) * 1.1;
      var vis = Math.cos(flux * 0.5), intensity = vis * vis;
      if (readout) readout.textContent = 'flux: ' + (flux / (2 * Math.PI)).toFixed(2) + ' phi0';

      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(124, 92, 252, 0.28)';
      ctx.lineWidth = Math.max(1.5, r * 0.035);
      ctx.stroke();

      var segs = 140;
      ctx.beginPath();
      for (var i = 0; i <= segs; i++) {
        var ang = (i / segs) * Math.PI * 2;
        var wave = Math.sin(ang * 9 - t * 2.8 + flux * 0.5) * r * 0.06 * (0.35 + 0.65 * intensity);
        var px = cx + (r + wave) * Math.cos(ang);
        var py = cy + (r + wave) * Math.sin(ang);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath();
      var col = [
        Math.round(purple[0] + (cyan[0] - purple[0]) * intensity),
        Math.round(purple[1] + (cyan[1] - purple[1]) * intensity),
        Math.round(purple[2] + (cyan[2] - purple[2]) * intensity)
      ];
      ctx.strokeStyle = 'rgba(' + col.join(',') + ',' + (0.3 + 0.65 * intensity) + ')';
      ctx.lineWidth = Math.max(1.8, r * 0.045);
      ctx.stroke();

      var ex = cx + r, ey = cy;
      var glow = ctx.createRadialGradient(ex, ey, 0, ex, ey, r * 0.42);
      glow.addColorStop(0, 'rgba(56, 189, 248,' + (0.22 + 0.63 * intensity) + ')');
      glow.addColorStop(1, 'rgba(56, 189, 248, 0)');
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(ex, ey, r * 0.42, 0, Math.PI * 2);
      ctx.fill();
    }

    function frame(now) { draw((now - t0) * 0.001); raf = requestAnimationFrame(frame); }
    function start() { if (!raf && !state.paused && state.visible && !reduced()) raf = requestAnimationFrame(frame); }
    function stop() { if (raf) { cancelAnimationFrame(raf); raf = null; } }

    resize();
    draw(0);
    observe(card, state, start, stop);

    var inst = {
      pause: function () { state.paused = true; stop(); },
      resume: function () { state.paused = false; start(); }
    };
    instances.push(inst);
    if (globalPaused) inst.pause(); else start();
    return inst;
  }

  function setPaused(on) {
    globalPaused = on;
    for (var i = 0; i < instances.length; i++) {
      if (on) instances[i].pause(); else instances[i].resume();
    }
  }

  function init() {
    var dividers = document.querySelectorAll('[data-quantum-divider]');
    for (var i = 0; i < dividers.length; i++) mountTunneling(dividers[i]);
    var rings = document.querySelectorAll('[data-quantum-ring]');
    for (var j = 0; j < rings.length; j++) mountRing(rings[j]);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  global.QuantumArtifacts = { setPaused: setPaused, instances: instances };
})(window);
