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
    var time = (now - t0) * 0.001;
    alpha += (want - alpha) * 0.14;
    if (want === 0 && alpha < 0.02) { raf = 0; return; }
    field(time);
    packet(time);
    raf = requestAnimationFrame(frame);
  }

  function start() {
    if (!raf) raf = requestAnimationFrame(frame);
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

  function onMove(e) {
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
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var doc = document.documentElement;
      var max = Math.max(1, doc.scrollHeight - global.innerHeight);
      var p = Math.min(1, Math.max(0, global.scrollY / max));
      doc.style.setProperty('--q-scroll', p.toFixed(4));
      doc.style.setProperty('--q-y-scroll', global.scrollY.toFixed(1) + 'px');
      // the background fields drift with the page, so scrolling reads as motion in the field
      var fields = document.querySelectorAll('[data-quantum-wave]');
      for (var i = 0; i < fields.length; i++) {
        var r = fields[i].getBoundingClientRect();
        var mid = (r.top + r.height / 2) / global.innerHeight;   // 0 top .. 1 bottom
        if (mid < 0) mid = 0; else if (mid > 1) mid = 1;
        fields[i].style.setProperty('--q-drift', (mid - 0.5).toFixed(3));
      }
    });
  }

  function init() {
    var hosts = document.querySelectorAll('.btn, .scard, .chip');
    for (var i = 0; i < hosts.length; i++) hosts[i].setAttribute('data-q-hover', '');
    var bar = document.createElement('div');
    bar.className = 'q-progress';
    bar.setAttribute('aria-hidden', 'true');
    bar.appendChild(document.createElement('span'));
    document.body.appendChild(bar);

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
    }
    global.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  global.QuantumUI = { enter: enter, leave: leave, refresh: onScroll };
})(window);
