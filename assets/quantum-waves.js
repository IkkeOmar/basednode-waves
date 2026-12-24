/**
 * quantum-waves.js — Lightweight dark-cosmic quantum wave background engine
 * Zero dependencies. Auto-initializes on any <canvas data-quantum-wave="...">.
 *
 * Modes: double-slit | coherent | tunneling | harmonic | aharonov-bohm | talbot
 * Optional data attributes:
 *   data-opacity="0.30"   Canvas CSS opacity (default: 0.35)
 *   data-speed="0.7"      Time multiplier (default: 0.7)
 *   data-gain="1.0"       Brightness multiplier (default: 1.0)
 *   data-mix="0.5"        0 = purple (#7c5cfc) dominant, 1 = cyan (#38bdf8) dominant
 *   data-v0="0.62"        Barrier height for tunneling mode (0.15 - 1.0)
 *   data-scale="0.45"     Off-screen field resolution multiplier (default: 1.0)
 *   data-cols="320"      Explicit field width in pixels, overrides data-scale
 */
(function () {
  'use strict';

  const BG_R = 11, BG_G = 13, BG_B = 23; // #0b0d17
  const LBG_R = 245, LBG_G = 246, LBG_B = 251; // #f5f6fb
  const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function isLight() {
    return document.documentElement.getAttribute('data-theme') === 'light';
  }

  function sampleCosmic(val, phaseNorm, gain, mix) {
    const g = Math.max(0, Math.min(1, val * gain));
    const pBias = Math.max(0, Math.min(1, mix + 0.42 * phaseNorm));
    const rBase = 124 * (1 - pBias) + 56 * pBias;
    const gBase = 92 * (1 - pBias) + 189 * pBias;
    const bBase = 252 * (1 - pBias) + 248 * pBias;
    const glow = Math.pow(g, 1.35);
    if (isLight()) {
      const rL = 91 * (1 - pBias) + 2 * pBias;
      const gL = 61 * (1 - pBias) + 132 * pBias;
      const bL = 240 * (1 - pBias) + 199 * pBias;
      const a = Math.min(0.88, Math.pow(g, 1.05) * 0.86);
      return [
        Math.max(0, Math.round(LBG_R + (rL - LBG_R) * a)),
        Math.max(0, Math.round(LBG_G + (gL - LBG_G) * a)),
        Math.max(0, Math.round(LBG_B + (bL - LBG_B) * a))
      ];
    }
    const core = Math.pow(g, 3.0) * 180;

    return [
      Math.min(255, BG_R + rBase * glow + core),
      Math.min(255, BG_G + gBase * glow + core),
      Math.min(255, BG_B + bBase * glow + core)
    ];
  }

  function hermite(n, x) {
    if (n === 0) return 1;
    if (n === 1) return 2 * x;
    if (n === 2) return 4 * x * x - 2;
    if (n === 3) return 8 * x * x * x - 12 * x;
    return 16 * Math.pow(x, 4) - 48 * x * x + 12;
  }

  function factorial(n) {
    let r = 1;
    for (let i = 2; i <= n; i++) r *= i;
    return r;
  }

  function initCanvas(canvas) {
    const mode = (canvas.dataset.quantumWave || 'double-slit').toLowerCase();
    const speed = parseFloat(canvas.dataset.speed || '0.7');
    const gain = parseFloat(canvas.dataset.gain || '1.0');
    const mix = parseFloat(canvas.dataset.mix || '0.5');
    const v0 = parseFloat(canvas.dataset.v0 || '0.62');
    // data-scale shrinks the off-screen pixel field (CPU cost), not the canvas size.
    const scale = parseFloat(canvas.dataset.scale || '1');
    if (canvas.dataset.opacity) canvas.style.opacity = canvas.dataset.opacity;

    const ctx = canvas.getContext('2d', { alpha: false });
    const fieldCanvas = document.createElement('canvas');
    const fieldCtx = fieldCanvas.getContext('2d');

    let W = 0, H = 0, DPR = 1;
    let fieldW = 200, fieldH = 120;
    let fieldImg = null, fieldData = null;

    let mouseX = 0.5, mouseY = 0.5;
    let smoothX = 0.5, smoothY = 0.5;
    let time = 0;
    let scrollP = 0;
    let visible = true;
    let userPaused = false;
    let rafId = null;
    let lastTs = 0;

    // Tunneling state
    const packet = { x: -0.36, dir: 1, sigma: 0.09, k: 11 };

    function resize() {
      const rect = canvas.getBoundingClientRect();
      W = Math.max(1, Math.floor(rect.width));
      H = Math.max(1, Math.floor(rect.height));
      DPR = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(W * DPR);
      canvas.height = Math.floor(H * DPR);
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);

      // data-cols overrides the field resolution, and drops on narrow screens so
      // phones never pay desktop pixel cost.
      const colsAttr = parseFloat(canvas.dataset.cols || '0');
      const targetCols = colsAttr > 0
        ? Math.max(60, Math.round(colsAttr * (W < 640 ? 0.55 : 1)))
        : Math.max(60, Math.round((W < 640 ? 150 : 220) * scale));
      fieldW = targetCols;
      fieldH = Math.max(60, Math.round(targetCols * (H / Math.max(1, W))));
      fieldCanvas.width = fieldW;
      fieldCanvas.height = fieldH;
      fieldImg = fieldCtx.createImageData(fieldW, fieldH);
      fieldData = fieldImg.data;
    }

    function renderDoubleSlit() {
      const s1x = 0.34 * fieldW, s1y = 0.40 * fieldH;
      const s2x = 0.34 * fieldW, s2y = 0.60 * fieldH;
      const k = 0.42, omega = 3.8;
      // The relative phase drifts with time as well as the pointer: without the
      // time term the summed magnitude is time-invariant and the mode renders a still image.
      const phi = (mouseX - 0.5) * 3.0 + time * 0.9;
      let idx = 0;

      for (let y = 0; y < fieldH; y++) {
        const dy1 = y - s1y, dy2 = y - s2y;
        for (let x = 0; x < fieldW; x++) {
          const r1 = Math.hypot(x - s1x, dy1) + 0.001;
          const r2 = Math.hypot(x - s2x, dy2) + 0.001;
          const a1 = 1 / (0.14 * r1 + 1.0);
          const a2 = 1 / (0.14 * r2 + 1.0);
          const p1 = k * r1 - omega * time;
          const p2 = k * r2 - omega * time + phi;
          const re = a1 * Math.cos(p1) + a2 * Math.cos(p2);
          const im = a1 * Math.sin(p1) + a2 * Math.sin(p2);
          const col = sampleCosmic(Math.hypot(re, im) * 1.15, Math.sin(p1 - p2), gain, mix);
          fieldData[idx++] = col[0];
          fieldData[idx++] = col[1];
          fieldData[idx++] = col[2];
          fieldData[idx++] = 255;
        }
      }
      fieldCtx.putImageData(fieldImg, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(fieldCanvas, 0, 0, W, H);
    }

    // Hero variant of the double slit, ported from artifact-double-slit.html:
    // sources far left so the fringes sweep the whole viewport, slower and wider
    // than the section field, and the pointer modulates the relative phase.
    function renderCoherent() {
      // Smooth pointer easing; emitters stay completely stationary so the
      // background never shifts around — mouseX ONLY modulates the diffraction pattern.
      smoothX += (mouseX - smoothX) * 0.08;

      const x1 = 0.16 * fieldW;
      const sep = fieldH * (0.14 + 0.025 * Math.sin(time * 0.30));
      const y1 = fieldH * 0.5 - sep;
      const y2 = fieldH * 0.5 + sep;
      const phi = (smoothX - 0.5) * Math.PI * 5.0 + time * 0.18;
      const k = 0.22, omega = 1.75;
      let idx = 0;

      for (let y = 0; y < fieldH; y++) {
        const dy1 = y - y1, dy2 = y - y2;
        for (let x = 0; x < fieldW; x++) {
          const dx = x - x1;
          const r1 = Math.sqrt(dx * dx + dy1 * dy1) + 1e-3;
          const r2 = Math.sqrt(dx * dx + dy2 * dy2) + 1e-3;
          const a1 = Math.sin(k * r1 - omega * time) / Math.pow(r1 * 0.052 + 1, 0.55);
          const a2 = Math.sin(k * r2 - omega * time + phi) / Math.pow(r2 * 0.052 + 1, 0.55);
          const amp = (a1 + a2) * 0.5;
          const intensity = Math.min(1, amp * amp * 1.55) * gain;
          const m = Math.max(0, Math.min(1, mix + (r1 - r2) * 0.018));
          if (isLight()) {
            const a = Math.min(0.86, intensity * 0.85);
            const rB = 91 + (2 - 91) * m, gB = 61 + (132 - 61) * m, bB = 240 + (199 - 240) * m;
            fieldData[idx++] = Math.round(LBG_R + (rB - LBG_R) * a);
            fieldData[idx++] = Math.round(LBG_G + (gB - LBG_G) * a);
            fieldData[idx++] = Math.round(LBG_B + (bB - LBG_B) * a);
          } else {
            fieldData[idx++] = Math.min(255, BG_R + (124 + (56 - 124) * m) * intensity);
            fieldData[idx++] = Math.min(255, BG_G + (92 + (189 - 92) * m) * intensity);
            fieldData[idx++] = Math.min(255, BG_B + (252 + (248 - 252) * m) * intensity);
          }
          fieldData[idx++] = 255;
        }
      }
      fieldCtx.putImageData(fieldImg, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(fieldCanvas, 0, 0, W, H);
    }

    function renderTalbot() {
      const emitters = 13;
      const spacing = (fieldH / (emitters - 2)) * (0.92 + (mouseY - 0.5) * 0.28);
      const startY = (fieldH - (emitters - 1) * spacing) / 2;
      const k = 0.62 + (mouseX - 0.5) * 0.18;
      const omega = 2.4;
      let idx = 0;

      for (let py = 0; py < fieldH; py++) {
        for (let px = 0; px < fieldW; px++) {
          const x = px + 6;
          let re = 0, im = 0;
          for (let e = 0; e < emitters; e++) {
            const dy = py - (startY + e * spacing);
            const r = Math.hypot(x, dy);
            const phase = k * r - omega * time;
            const atten = 1 / Math.sqrt(r + 6);
            re += Math.cos(phase) * atten;
            im += Math.sin(phase) * atten;
          }
          const fadeX = Math.max(0, 1 - Math.pow(px / fieldW, 2.2));
          const col = sampleCosmic(Math.hypot(re, im) * 0.92 * fadeX, Math.atan2(im, re) / Math.PI, gain, mix);
          fieldData[idx++] = col[0];
          fieldData[idx++] = col[1];
          fieldData[idx++] = col[2];
          fieldData[idx++] = 255;
        }
      }
      fieldCtx.putImageData(fieldImg, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(fieldCanvas, 0, 0, W, H);
    }

    function renderHarmonic() {
      const n1 = 2, m1 = 1, n2 = 1, m2 = 3;
      const E1 = n1 + m1 + 1, E2 = n2 + m2 + 1;
      const c1 = 1 / Math.sqrt(Math.pow(2, n1 + m1) * factorial(n1) * factorial(m1));
      const c2 = 1 / Math.sqrt(Math.pow(2, n2 + m2) * factorial(n2) * factorial(m2));
      const cos1 = Math.cos(-E1 * time), sin1 = Math.sin(-E1 * time);
      const cos2 = Math.cos(-E2 * time), sin2 = Math.sin(-E2 * time);
      const aspect = fieldW / fieldH;
      const range = 3.2;
      let idx = 0;

      for (let py = 0; py < fieldH; py++) {
        const y = ((py / fieldH) * 2 - 1) * range;
        const gy = Math.exp(-0.5 * y * y);
        const hy1 = hermite(m1, y), hy2 = hermite(m2, y);
        for (let px = 0; px < fieldW; px++) {
          const x = ((px / fieldW) * 2 - 1) * range * aspect * 0.72;
          const env = Math.exp(-0.5 * x * x) * gy;
          const psi1 = c1 * hermite(n1, x) * hy1 * env;
          const psi2 = c2 * hermite(n2, x) * hy2 * env;
          const re = psi1 * cos1 + psi2 * cos2;
          const im = psi1 * sin1 + psi2 * sin2;
          const prob = Math.hypot(re, im) * 1.65;
          const contour = 0.85 + 0.15 * Math.cos(prob * 26);
          const col = sampleCosmic(prob * contour, Math.atan2(im, re) / Math.PI, gain, mix);
          fieldData[idx++] = col[0];
          fieldData[idx++] = col[1];
          fieldData[idx++] = col[2];
          fieldData[idx++] = 255;
        }
      }
      fieldCtx.putImageData(fieldImg, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(fieldCanvas, 0, 0, W, H);
    }

    function renderTunneling(dt) {
      const light = isLight();
      ctx.fillStyle = light ? '#f5f6fb' : '#0b0d17';
      ctx.fillRect(0, 0, W, H);

      const bx1 = W * 0.48;
      const bWidth = Math.max(18, W * 0.045);
      const centerY = H * 0.52;

      // Subtle Apple-style frosted glass barrier
      const bGrad = ctx.createLinearGradient(bx1, H * 0.16, bx1 + bWidth, H * 0.84);
      bGrad.addColorStop(0, light ? 'rgba(104, 70, 240, 0.06)' : 'rgba(124, 92, 252, 0.10)');
      bGrad.addColorStop(0.5, light ? 'rgba(2, 132, 199, 0.05)' : 'rgba(56, 189, 248, 0.07)');
      bGrad.addColorStop(1, light ? 'rgba(104, 70, 240, 0.06)' : 'rgba(124, 92, 252, 0.10)');
      ctx.fillStyle = bGrad;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(bx1, H * 0.16, bWidth, H * 0.68, 8);
      else ctx.rect(bx1, H * 0.16, bWidth, H * 0.68);
      ctx.fill();
      ctx.strokeStyle = light ? 'rgba(104, 70, 240, 0.18)' : 'rgba(148, 163, 184, 0.18)';
      ctx.lineWidth = 1;
      ctx.stroke();

      // Quiet baseline reference hairline
      ctx.strokeStyle = light ? 'rgba(15, 23, 42, 0.05)' : 'rgba(255, 255, 255, 0.05)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, centerY);
      ctx.lineTo(W, centerY);
      ctx.stroke();

      // True continuous boomerang: glides completely off-screen (> 4*sigma beyond edges),
      // reverses smoothly while invisible off-screen (zero teleport, zero pop-in).
      packet.x += packet.dir * dt * speed * 0.115;

      if (packet.dir === 1 && packet.x >= 1.38) {
        packet.x = 1.38;
        packet.dir = -1;
      } else if (packet.dir === -1 && packet.x <= -0.38) {
        packet.x = -0.38;
        packet.dir = 1;
      }

      const barrierLeft = 0.48;
      const bwNorm = bWidth / W;
      const barrierRight = barrierLeft + bwNorm;
      const tAmp = Math.min(0.82, Math.max(0.28, Math.exp(-v0 * 1.20)));
      const rAmp = Math.sqrt(Math.max(0.08, 1 - tAmp * tAmp)) * 0.30;
      const samples = W < 640 ? 140 : 240;
      const sigmaPx = packet.sigma * W;
      const dir = packet.dir;

      const pts = [];
      for (let s = 0; s <= samples; s++) {
        const xn = s / samples;
        const x = xn * W;
        let amp = 0;

        if (dir === 1) {
          // Left -> Right
          if (xn < barrierLeft) {
            const dInc = (xn - packet.x) * W;
            amp += Math.exp(-(dInc * dInc) / (2 * sigmaPx * sigmaPx)) * Math.cos(packet.k * xn - time * 1.15);
            const dRefl = (xn - (2 * barrierLeft - packet.x)) * W;
            amp -= rAmp * Math.exp(-(dRefl * dRefl) / (2 * sigmaPx * sigmaPx)) * Math.cos(-packet.k * xn - time * 1.15);
          } else if (xn <= barrierRight) {
            const local = (xn - barrierLeft) / bwNorm;
            const dEdge = (barrierLeft - packet.x) * W;
            amp += Math.exp(-(dEdge * dEdge) / (2 * sigmaPx * sigmaPx)) * Math.exp(-local * 1.8 * v0) * Math.cos(packet.k * barrierLeft - time * 1.15);
          } else {
            const dTrans = (xn - packet.x) * W;
            amp += tAmp * Math.exp(-(dTrans * dTrans) / (2 * sigmaPx * sigmaPx)) * Math.cos(packet.k * xn - time * 1.15);
          }
        } else {
          // Right -> Left (symmetric boomerang return!)
          if (xn > barrierRight) {
            const dInc = (xn - packet.x) * W;
            amp += Math.exp(-(dInc * dInc) / (2 * sigmaPx * sigmaPx)) * Math.cos(-packet.k * xn - time * 1.15);
            const dRefl = (xn - (2 * barrierRight - packet.x)) * W;
            amp -= rAmp * Math.exp(-(dRefl * dRefl) / (2 * sigmaPx * sigmaPx)) * Math.cos(packet.k * xn - time * 1.15);
          } else if (xn >= barrierLeft) {
            const local = (barrierRight - xn) / bwNorm;
            const dEdge = (barrierRight - packet.x) * W;
            amp += Math.exp(-(dEdge * dEdge) / (2 * sigmaPx * sigmaPx)) * Math.exp(-local * 1.8 * v0) * Math.cos(-packet.k * barrierRight - time * 1.15);
          } else {
            const dTrans = (xn - packet.x) * W;
            amp += tAmp * Math.exp(-(dTrans * dTrans) / (2 * sigmaPx * sigmaPx)) * Math.cos(-packet.k * xn - time * 1.15);
          }
        }

        const y = centerY - amp * (H * 0.15) * gain;
        pts.push([x, y]);
      }

      const wg = ctx.createLinearGradient(0, centerY, W, centerY);
      wg.addColorStop(0, light ? 'rgba(104, 70, 240, 0.0)' : 'rgba(124, 92, 252, 0.0)');
      wg.addColorStop(0.16, light ? 'rgba(104, 70, 240, 0.55)' : 'rgba(124, 92, 252, 0.72)');
      wg.addColorStop(0.50, light ? 'rgba(14, 165, 233, 0.65)' : 'rgba(56, 189, 248, 0.85)');
      wg.addColorStop(0.84, light ? 'rgba(13, 148, 136, 0.52)' : 'rgba(45, 212, 191, 0.68)');
      wg.addColorStop(1, light ? 'rgba(13, 148, 136, 0.0)' : 'rgba(45, 212, 191, 0.0)');

      ctx.save();
      ctx.beginPath();
      ctx.moveTo(pts[0][0], pts[0][1]);
      for (let j = 1; j < pts.length - 1; j++) {
        const xc = (pts[j][0] + pts[j + 1][0]) * 0.5;
        const yc = (pts[j][1] + pts[j + 1][1]) * 0.5;
        ctx.quadraticCurveTo(pts[j][0], pts[j][1], xc, yc);
      }
      ctx.strokeStyle = wg;
      ctx.lineWidth = 5;
      ctx.globalAlpha = light ? 0.20 : 0.15;
      ctx.stroke();

      ctx.lineWidth = 1.4;
      ctx.globalAlpha = light ? 0.88 : 0.74;
      ctx.stroke();
      ctx.restore();
    }

    function renderAharonovBohm() {
      ctx.fillStyle = isLight() ? '#f5f6fb' : '#0b0d17';
      ctx.fillRect(0, 0, W, H);
      const cx = W / 2, cy = H / 2;
      const R = Math.min(W, H) * 0.32;
      const fluxPhi = ((mouseX - 0.5) * 2) * Math.PI * 2;
      const intensity = Math.pow(Math.cos(fluxPhi * 0.5), 2);

      // Ring
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.stroke();

      ctx.strokeStyle = 'rgba(56, 189, 248, 0.38)';
      ctx.lineWidth = 1.25;
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.stroke();

      // Core solenoid
      ctx.strokeStyle = 'rgba(124, 92, 252, 0.5)';
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.arc(cx, cy, R * 0.24, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);

      // Traveling pulses
      const phase = (time * 0.45) % 1;
      [Math.PI + phase * Math.PI, Math.PI - phase * Math.PI].forEach((a, i) => {
        const px = cx + Math.cos(a) * R;
        const py = cy + Math.sin(a) * R;
        const pg = ctx.createRadialGradient(px, py, 1, px, py, 16);
        pg.addColorStop(0, '#ffffff');
        pg.addColorStop(0.35, i === 0 ? '#38bdf8' : '#7c5cfc');
        pg.addColorStop(1, 'rgba(11,13,23,0)');
        ctx.fillStyle = pg;
        ctx.beginPath();
        ctx.arc(px, py, 16, 0, Math.PI * 2);
        ctx.fill();
      });

      // Output glow
      const ex = cx + R;
      const eg = ctx.createRadialGradient(ex, cy, 1, ex, cy, 14 + intensity * 22);
      eg.addColorStop(0, `rgba(255,255,255,${0.25 + intensity * 0.7})`);
      eg.addColorStop(0.45, `rgba(56,189,248,${intensity * 0.75})`);
      eg.addColorStop(1, 'rgba(11,13,23,0)');
      ctx.fillStyle = eg;
      ctx.beginPath();
      ctx.arc(ex, cy, 14 + intensity * 22, 0, Math.PI * 2);
      ctx.fill();
    }

    function drawFrame(dt) {
      if (mode === 'double-slit') renderDoubleSlit();
      else if (mode === 'coherent') renderCoherent();
      else if (mode === 'talbot') renderTalbot();
      else if (mode === 'harmonic') renderHarmonic();
      else if (mode === 'tunneling') renderTunneling(dt);
      else if (mode === 'aharonov-bohm') renderAharonovBohm();
    }

    function loop(ts) {
      if (!visible) {
        rafId = null;
        return;
      }
      const dt = Math.min(0.05, (ts - lastTs) / 1000 || 0.016);
      lastTs = ts;
      time += dt * speed;
      drawFrame(dt);
      rafId = requestAnimationFrame(loop);
    }

    function start() {
      if (!rafId && visible && !reducedMotion) {
        lastTs = performance.now();
        rafId = requestAnimationFrame(loop);
      }
    }

    // Track pointer subtly on window so pointer-events: none canvases still react
    function onPointer(e) {
      const rect = canvas.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        mouseX = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
        mouseY = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
      }
    }
    window.addEventListener('pointermove', onPointer, { passive: true });
    window.addEventListener('resize', resize, { passive: true });

    // Pause when scrolled out of view
    let io = null;
    if ('IntersectionObserver' in window) {
      io = new IntersectionObserver((entries) => {
        visible = entries[0].isIntersecting;
        if (visible && !userPaused) start();
        else if (!visible && rafId) { cancelAnimationFrame(rafId); rafId = null; }
      }, { threshold: 0.02 });
      io.observe(canvas);
    }

    resize();
    drawFrame(0.016); // Always paint initial frame (also covers reduced motion)
    start();

    return {
      canvas: canvas,
      mode: mode,
      pause: function () {
        userPaused = true;
        if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
      },
      resume: function () {
        userPaused = false;
        if (visible) start();
      },
      // scrolling scrubs the field: the animation clock advances with the scroll
      // position, so the interference pattern moves while the page moves
      setScroll: function (p) {
        if (mode !== 'tunneling') time += (p - scrollP) * 6.0;
        scrollP = p;
      },
      destroy: function () {
        this.pause();
        window.removeEventListener('pointermove', onPointer);
        window.removeEventListener('resize', resize);
        if (io) io.disconnect();
        canvas.remove();
      }
    };
  }

  const instances = [];

  function boot() {
    document.querySelectorAll('canvas[data-quantum-wave]').forEach(function (c) {
      instances.push(initCanvas(c));
    });
  }

  window.QuantumWaves = {
    instances: instances,
    pause: function () { instances.forEach(function (i) { i.pause(); }); },
    resume: function () { instances.forEach(function (i) { i.resume(); }); },
    destroy: function () { instances.forEach(function (i) { i.destroy(); }); }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();