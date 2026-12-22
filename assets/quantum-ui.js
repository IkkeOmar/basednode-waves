/**
 * quantum-ui.js
 * Interaction-driven quantum field, etched into the interface.
 *
 *   hover  -> a two-source interference field is drawn into the hovered element,
 *             centred on the pointer, plus a wave packet that runs along its border
 *   scroll -> a progress wave under the header, section sweeps on enter, and the
 *             background fields drift with the scroll position
 *
 * One canvas is reused for every hover target, so the cost is one small buffer
 * while the pointer is over something and nothing at all when it is not.
 * Respects prefers-reduced-motion: no canvas work, CSS only.
 */
(function (global) {
  'use strict';

  var PURPLE = [124, 92, 252];
  var CYAN = [56, 189, 248];
  var reduce = !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);

  var canvas = null, ctx = null, off = null, offCtx = null, img = null;
  var target = null, raf = 0, t0 = performance.now();
  var ptr = { x: 0.5, y: 0.5 };
  var alpha = 0, want = 0, rw = 0, rh = 0;

  function ensure() {
    if (canvas) return;
    canvas = document.createElement('canvas');
    canvas.className = 'q-etch';
    canvas.setAttribute('aria-hidden', 'true');
    ctx = canvas.getContext('2d');
    off = document.createElement('canvas');
    offCtx = off.getContext('2d');
  }

  function size() {
    var r = target.getBoundingClientRect();
    var dpr = Math.min(global.devicePixelRatio || 1, 1.5);
    canvas.width = Math.max(2, Math.round(r.width * dpr));
    canvas.height = Math.max(2, Math.round(r.height * dpr));
    rw = Math.max(24, Math.min(150, Math.round(r.width * 0.45)));
    rh = Math.max(16, Math.min(80, Math.round(r.height * 0.45)));
    off.width = rw;
    off.height = rh;
    img = offCtx.createImageData(rw, rh);
  }

  function field(time) {
    var d = img.data, i = 0;
    var sx = ptr.x * rw, sy = ptr.y * rh;
    var sx2 = rw - sx, sy2 = rh - sy;
    for (var y = 0; y < rh; y++) {
      for (var x = 0; x < rw; x++) {
        var r1 = Math.sqrt((x - sx) * (x - sx) + (y - sy) * (y - sy)) + 0.001;
        var r2 = Math.sqrt((x - sx2) * (x - sx2) + (y - sy2) * (y - sy2)) + 0.001;
        var a = (Math.sin(0.85 * r1 - 4.6 * time) / Math.pow(r1 * 0.07 + 1, 0.6) +
                 Math.sin(0.85 * r2 - 4.6 * time + 1.1) / Math.pow(r2 * 0.07 + 1, 0.6)) * 0.5;
        var I = a * a * 1.55;
        if (I > 1) I = 1;
        var k = 0.5 + (r1 - r2) * 0.02;
        if (k < 0) k = 0; else if (k > 1) k = 1;
        d[i++] = PURPLE[0] + (CYAN[0] - PURPLE[0]) * k;
        d[i++] = PURPLE[1] + (CYAN[1] - PURPLE[1]) * k;
        d[i++] = PURPLE[2] + (CYAN[2] - PURPLE[2]) * k;
        d[i++] = 255 * I * alpha * 0.5;
      }
    }
    offCtx.putImageData(img, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(off, 0, 0, canvas.width, canvas.height);
  }

  function packet(time) {
    var w = canvas.width, h = canvas.height;
    var per = 2 * (w + h);
    var rad = Math.min(parseFloat(getComputedStyle(target).borderTopLeftRadius) || 0, Math.min(w, h) / 2);
    ctx.save();
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(1, 1, w - 2, h - 2, rad);
    else ctx.rect(1, 1, w - 2, h - 2);
    ctx.setLineDash([Math.max(18, per * 0.07), per]);
    ctx.lineDashOffset = -time * per * 0.32;
    ctx.lineWidth = Math.max(1.5, w * 0.004);
    var g = ctx.createLinearGradient(0, 0, w, 0);
    g.addColorStop(0, 'rgba(56,189,248,' + (0.95 * alpha) + ')');
    g.addColorStop(0.5, 'rgba(124,92,252,' + (0.95 * alpha) + ')');
    g.addColorStop(1, 'rgba(56,189,248,' + (0.95 * alpha) + ')');
    ctx.strokeStyle = g;
    ctx.stroke();
    ctx.restore();
  }

  function frame(now) {
    if (motionOff) { raf = 0; return; }
    var time = (now - t0) * 0.001;
    alpha += (want - alpha) * 0.14;
    if (want === 0 && alpha < 0.02) { raf = 0; return; }
    field(time);
    packet(time);
    raf = requestAnimationFrame(frame);
  }

  function start() {
    if (!raf && !motionOff) raf = requestAnimationFrame(frame);
  }

  function enter(el) {
    if (reduce || el === target) return;
    ensure();
    if (target && target !== el) target.classList.remove('q-host');
    target = el;
    el.classList.add('q-host');
    if (canvas.parentNode !== el) el.appendChild(canvas);
    size();
    want = 1;
    start();
  }

  function leave(el) {
    if (el !== target) return;
    want = 0;
    start();
  }

  // The "n = x" group is one field: a faint glow follows the pointer across the
  // whole group instead of every card lighting up on its own.
  var glowEl = null;
  function groupGlow(e) {
    var g = e.target.closest ? e.target.closest('.catv3') : null;
    if (g !== glowEl) {
      if (glowEl) glowEl.classList.remove('is-q-lit');
      glowEl = g;
      if (glowEl) glowEl.classList.add('is-q-lit');
    }
    if (glowEl) {
      var r = glowEl.getBoundingClientRect();
      glowEl.style.setProperty('--q-x', (e.clientX - r.left).toFixed(0) + 'px');
      glowEl.style.setProperty('--q-y', (e.clientY - r.top).toFixed(0) + 'px');
    }
  }
  function clearGlow() {
    if (glowEl) glowEl.classList.remove('is-q-lit');
    glowEl = null;
  }

  function onMove(e) {
    if (!motionOff) groupGlow(e);
    var el = e.target.closest ? e.target.closest('[data-q-hover]') : null;
    if (!el) { if (target) leave(target); return; }
    var r = el.getBoundingClientRect();
    ptr.x = Math.min(1, Math.max(0, (e.clientX - r.left) / Math.max(1, r.width)));
    ptr.y = Math.min(1, Math.max(0, (e.clientY - r.top) / Math.max(1, r.height)));
    el.style.setProperty('--q-x', (e.clientX - r.left).toFixed(1) + 'px');
    el.style.setProperty('--q-y', (e.clientY - r.top).toFixed(1) + 'px');
    enter(el);
  }

  // ---------------------------------------------------------------- scroll
  var ticking = false, bar = null, fill = null, head = null, barW = 0;
  var fields = [], fieldMid = [];

  // Offsets are measured once, never per scroll frame: reading layout inside the
  // scroll loop forces a synchronous reflow on every tick.
  function measure() {
    fields = Array.prototype.slice.call(document.querySelectorAll('[data-quantum-wave]'));
    fieldMid = fields.map(function (c) {
      var r = c.getBoundingClientRect();
      return r.top + global.scrollY + r.height / 2;
    });
    barW = bar ? bar.getBoundingClientRect().width : 0;
  }

  function onScroll() {
    if (ticking || motionOff) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var max = Math.max(1, document.documentElement.scrollHeight - global.innerHeight);
      var y = global.scrollY;
      var p = Math.min(1, Math.max(0, y / max));

      // transform only: the compositor can move these without a layout pass
      if (fill) fill.style.transform = 'scaleX(' + p.toFixed(4) + ')';
      if (head) head.style.transform = 'translate3d(' + (p * barW).toFixed(1) + 'px,0,0)';

      var inst = global.QuantumWaves && global.QuantumWaves.instances;
      if (inst) for (var i = 0; i < inst.length; i++) if (inst[i].setScroll) inst[i].setScroll(p);

      for (var j = 0; j < fields.length; j++) {
        var mid = (fieldMid[j] - y) / global.innerHeight;   // 0 top .. 1 bottom
        if (mid < 0) mid = 0; else if (mid > 1) mid = 1;
        fields[j].style.transform = 'translate3d(0,' + ((mid - 0.5) * 10).toFixed(2) + 'px,0) scale(1.06)';
      }
    });
  }

  // ------------------------------------------------------------ pause control
  // Continuous ambient motion needs a way to stop it (WCAG 2.2.2).
  var PAUSE_KEY = 'bn-waves-paused';
  var pauseBtn = null;
  var motionOff = false;   // true while the pause control or reduced motion is on

  // SMIL animation inside the figures follows the pause control and the
  // reduced-motion setting, exactly like the canvases do.
  function setSvgMotion(on) {
    var svgs = document.querySelectorAll('svg');
    for (var i = 0; i < svgs.length; i++) {
      var s = svgs[i];
      if (!s.pauseAnimations) continue;
      try {
        if (on) s.unpauseAnimations();
        else s.pauseAnimations();
      } catch (e) { /* older engines */ }
    }
  }

  function setPaused(on, remember) {
    motionOff = !!on;
    // the stylesheet freezes every CSS animation and transition on this class,
    // so pausing is not only about the canvases
    document.documentElement.classList.toggle('is-motion-off', motionOff);
    var QW = global.QuantumWaves;
    if (QW) {
      if (on) QW.pause();
      else QW.resume();
    }
    var QA = global.QuantumArtifacts;
    if (QA) QA.setPaused(on);
    setSvgMotion(!on);
    if (pauseBtn) {
      pauseBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
      pauseBtn.classList.toggle('is-paused', on);
      pauseBtn.setAttribute('aria-label', label(on));
    }
    if (remember) { try { localStorage.setItem(PAUSE_KEY, on ? '1' : '0'); } catch (e) {} }
  }

  // The control has no visible text, so the label follows the page language.
  function label(paused) {
    var da = (document.documentElement.lang || 'en').toLowerCase().indexOf('da') === 0;
    if (da) return paused ? 'Start bølgerne' : 'Sæt bølgerne på pause';
    return paused ? 'Start the background waves' : 'Pause the background waves';
  }

  function buildPause() {
    pauseBtn = document.createElement('button');
    pauseBtn.type = 'button';
    pauseBtn.className = 'q-pause';
    pauseBtn.innerHTML = '<span class="q-pause__ico" aria-hidden="true"></span>';
    pauseBtn.addEventListener('click', function () {
      setPaused(pauseBtn.getAttribute('aria-pressed') !== 'true', true);
    });
    var host = document.querySelector('.footer__bottom') ||
               document.querySelector('footer') || document.body;
    host.appendChild(pauseBtn);
    var saved = null;
    try { saved = localStorage.getItem(PAUSE_KEY); } catch (e) {}
    // a reduced-motion visitor gets no motion at all, whatever they saved before;
    // the button still lets them start it on purpose
    setPaused(reduce || saved === '1', false);
    if (global.MutationObserver) {
      new MutationObserver(function () {
        var on = pauseBtn.getAttribute('aria-pressed') === 'true';
        pauseBtn.setAttribute('aria-label', label(on));
      }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    }
  }

  function init() {
    var hosts = document.querySelectorAll('.btn, .chip');
    for (var i = 0; i < hosts.length; i++) hosts[i].setAttribute('data-q-hover', '');
    bar = document.createElement('div');
    bar.className = 'q-progress';
    bar.setAttribute('aria-hidden', 'true');
    fill = document.createElement('span');
    fill.className = 'q-progress__fill';
    head = document.createElement('i');
    head.className = 'q-progress__head';
    bar.appendChild(fill);
    bar.appendChild(head);
    document.body.appendChild(bar);
    buildPause();
    measure();
    global.addEventListener('resize', measure, { passive: true });

    var sections = document.querySelectorAll('section, .sec, .pagehead');
    for (var j = 0; j < sections.length; j++) sections[j].setAttribute('data-q-reveal', '');

    if ('IntersectionObserver' in global) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) en.target.classList.add('is-q-in');
        });
      }, { threshold: 0.12 });
      for (var k = 0; k < sections.length; k++) io.observe(sections[k]);
    } else {
      for (var m = 0; m < sections.length; m++) sections[m].classList.add('is-q-in');
    }

    if (!reduce) {
      global.addEventListener('pointermove', onMove, { passive: true });
      global.addEventListener('pointerdown', onMove, { passive: true });
      document.documentElement.addEventListener('pointerleave', clearGlow, { passive: true });
    }
    global.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  global.QuantumUI = { enter: enter, leave: leave, refresh: onScroll, setPaused: setPaused };
})(window);
