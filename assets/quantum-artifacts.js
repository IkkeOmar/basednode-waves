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
    var w = 0, h = 0, raf = null, lastTs = 0;
    var state = { visible: true, paused: false };

    // Single continuous off-screen boomerang packet:
    // Glides completely off-screen (-0.36 .. +1.36, > 4*sigma outside viewport),
    // reverses smoothly while invisible off-screen — zero teleport, zero pop-in.
    var pkt = { x: -0.36, dir: 1, sigma: 0.082, k: 18, phase: 0 };

    function isLight() {
      return document.documentElement.getAttribute('data-theme') === 'light';
    }

    function resize() {
      var rect = wrap.getBoundingClientRect();
      var dpr = Math.min(global.devicePixelRatio || 1, 2);
      w = Math.max(1, Math.floor(rect.width * dpr));
      h = Math.max(1, Math.floor(rect.height * dpr));
      canvas.width = w;
      canvas.height = h;
    }

    global.addEventListener('resize', resize, { passive: true });

    function draw() {
      var light = isLight();
      ctx.clearRect(0, 0, w, h);
      var midY = h * 0.5;
      var bLeft = 0.485, bWidthN = 0.030, bRight = bLeft + bWidthN;
      var bx = w * bLeft, bw = Math.max(12, w * bWidthN), bh = h * 0.72;

      // Quiet baseline reference hairline
      ctx.strokeStyle = light ? 'rgba(15, 23, 42, 0.07)' : 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, midY);
      ctx.lineTo(w, midY);
      ctx.stroke();

      // Subtle Apple-style frosted glass barrier
      var bGrad = ctx.createLinearGradient(bx, midY - bh * 0.5, bx + bw, midY + bh * 0.5);
      bGrad.addColorStop(0, light ? 'rgba(104, 70, 240, 0.08)' : 'rgba(124, 92, 252, 0.11)');
      bGrad.addColorStop(0.5, light ? 'rgba(2, 132, 199, 0.07)' : 'rgba(56, 189, 248, 0.09)');
      bGrad.addColorStop(1, light ? 'rgba(104, 70, 240, 0.08)' : 'rgba(124, 92, 252, 0.11)');
      ctx.fillStyle = bGrad;
      ctx.strokeStyle = light ? 'rgba(104, 70, 240, 0.24)' : 'rgba(56, 189, 248, 0.26)';
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(bx, midY - bh * 0.5, bw, bh, 6);
      else ctx.rect(bx, midY - bh * 0.5, bw, bh);
      ctx.fill();
      ctx.stroke();

      var samples = 240;
      var sigma = pkt.sigma;
      var k = pkt.k;
      var dir = pkt.dir;
      var c = pkt.x;
      var ph = pkt.phase;
      var tAmp = 0.56;
      var rAmp = 0.34;
      var pts = [];

      for (var i = 0; i <= samples; i++) {
        var u = i / samples;
        var x = u * w;
        var yVal = 0;

        if (dir === 1) {
          // Left -> Right
          if (u < bLeft) {
            var dInc = (u - c) / sigma;
            yVal += Math.exp(-dInc * dInc) * Math.cos(k * (u - c) - ph);
            var refC = 2 * bLeft - c;
            if (c > bLeft - sigma * 2.5) {
              var dRef = (u - refC) / sigma;
              yVal -= rAmp * Math.exp(-dRef * dRef) * Math.cos(-k * (u - refC) - ph);
            }
          } else if (u <= bRight) {
            var local = (u - bLeft) / bWidthN;
            var dB = (bLeft - c) / sigma;
            yVal += Math.exp(-dB * dB) * Math.exp(-local * 1.45) * Math.cos(k * (bLeft - c) - ph);
          } else {
            var dTr = (u - c) / (sigma * 1.08);
            yVal += tAmp * Math.exp(-dTr * dTr) * Math.cos(k * (u - c) - ph);
          }
        } else {
          // Right -> Left (symmetric boomerang return)
          if (u > bRight) {
            var dIncR = (u - c) / sigma;
            yVal += Math.exp(-dIncR * dIncR) * Math.cos(-k * (u - c) - ph);
            var refCR = 2 * bRight - c;
            if (c < bRight + sigma * 2.5) {
              var dRefR = (u - refCR) / sigma;
              yVal -= rAmp * Math.exp(-dRefR * dRefR) * Math.cos(k * (u - refCR) - ph);
            }
          } else if (u >= bLeft) {
            var localR = (bRight - u) / bWidthN;
            var dBR = (bRight - c) / sigma;
            yVal += Math.exp(-dBR * dBR) * Math.exp(-localR * 1.45) * Math.cos(-k * (bRight - c) - ph);
          } else {
            var dTrR = (u - c) / (sigma * 1.08);
            yVal += tAmp * Math.exp(-dTrR * dTrR) * Math.cos(-k * (u - c) - ph);
          }
        }

        pts.push([x, midY - yVal * h * 0.24]);
      }

      var grad = ctx.createLinearGradient(0, 0, w, 0);
      grad.addColorStop(0, light ? 'rgba(104, 70, 240, 0.0)' : 'rgba(56, 189, 248, 0.0)');
      grad.addColorStop(0.14, light ? 'rgba(104, 70, 240, 0.72)' : 'rgba(56, 189, 248, 0.80)');
      grad.addColorStop(0.50, light ? 'rgba(14, 165, 233, 0.85)' : 'rgba(124, 92, 252, 0.90)');
      grad.addColorStop(0.86, light ? 'rgba(13, 148, 136, 0.70)' : 'rgba(45, 212, 191, 0.76)');
      grad.addColorStop(1, light ? 'rgba(13, 148, 136, 0.0)' : 'rgba(45, 212, 191, 0.0)');

      ctx.save();
      ctx.beginPath();
      ctx.moveTo(pts[0][0], pts[0][1]);
      for (var j = 1; j < pts.length - 1; j++) {
        var xc = (pts[j][0] + pts[j + 1][0]) * 0.5;
        var yc = (pts[j][1] + pts[j + 1][1]) * 0.5;
        ctx.quadraticCurveTo(pts[j][0], pts[j][1], xc, yc);
      }
      ctx.strokeStyle = grad;
      ctx.lineWidth = Math.max(4, w * 0.005);
      ctx.globalAlpha = light ? 0.12 : 0.18;
      ctx.stroke();

      ctx.lineWidth = Math.max(1.4, w * 0.0016);
      ctx.globalAlpha = light ? 0.78 : 0.88;
      ctx.stroke();
      ctx.restore();
    }

    function frame(now) {
      var dt = Math.min(0.05, (now - lastTs) * 0.001 || 0.016);
      lastTs = now;

      // Smooth continuous off-screen boomerang (~14s across screen, ~22s full sweep)
      pkt.x += pkt.dir * dt * 0.085;
      pkt.phase += dt * 1.35;

      if (pkt.dir === 1 && pkt.x >= 1.36) {
        pkt.x = 1.36;
        pkt.dir = -1;
      } else if (pkt.dir === -1 && pkt.x <= -0.36) {
        pkt.x = -0.36;
        pkt.dir = 1;
      }

      draw();
      raf = requestAnimationFrame(frame);
    }

    function start() {
      if (!raf && !state.paused && state.visible && !reduced()) {
        lastTs = performance.now();
        raf = requestAnimationFrame(frame);
      }
    }
    function stop() { if (raf) { cancelAnimationFrame(raf); raf = null; } }

    resize();
    draw();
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
