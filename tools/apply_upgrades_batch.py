#!/usr/bin/env python3
"""Applies 4 site-wide upgrades to /home/omar/2026-12-20/basednode-waves:
  1. Clear, unmistakable .card__pick filter toggle buttons + working data-fit filtering on .scard
  2. Zero-cookie / GDPR-safe live session timer Easter egg on Missed-call tab figure (00:00 -> 99:59:59)
  3. Upscaled 5 cosmic glass animated glyphs for #security (.sec__glyph, 48x36)
  4. True Light & Dark mode toggle (#themeToggle) across CSS, quantum-waves.js, and all upscaled SVGs
"""
import os
import re

ROOT = "/home/omar/2026-12-20/basednode-waves"
HTML_PAGES = ("index.html", "services.html", "about.html", "contact.html", "privacy.html")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(text)


# -----------------------------------------------------------------------------
# 1. Update SVG generators to be Light & Dark theme-aware + add call timer attr
# -----------------------------------------------------------------------------
def patch_svg_generators():
    for rel in ("tools/upscale_figs.py", "tools/upscale_top_figs.py"):
        s = read(rel)
        # Switch hardcoded dark card gradient stops & rim to CSS variables
        s = s.replace(
            '<stop offset="0" stop-color="#1b2144" stop-opacity="0.92"/>',
            '<stop offset="0" stop-color="var(--svg-card-top)" stop-opacity="0.94"/>'
        )
        s = s.replace(
            '<stop offset="1" stop-color="#0f1329" stop-opacity="0.92"/>',
            '<stop offset="1" stop-color="var(--svg-card-bot)" stop-opacity="0.94"/>'
        )
        s = s.replace(
            'stroke="rgba(255,255,255,0.22)"',
            'stroke="var(--svg-rim)"'
        )
        s = s.replace(
            'stroke="rgba(233,236,245,0.16)"',
            'stroke="var(--svg-stroke)"'
        )
        s = s.replace(
            'stroke="rgba(233,236,245,0.14)"',
            'stroke="var(--svg-stroke)"'
        )
        s = s.replace(
            'stroke="rgba(233,236,245,0.18)"',
            'stroke="var(--svg-stroke)"'
        )
        s = s.replace(
            'stroke="rgba(233,236,245,0.22)"',
            'stroke="var(--svg-stroke)"'
        )
        s = s.replace(
            '<stop offset="1" stop-color="#0b0d17" stop-opacity="0"/>',
            '<stop offset="1" stop-color="var(--bg)" stop-opacity="0"/>'
        )
        # In upscale_figs.py, widen the missed-call timer pill and add data-call-timer
        if rel == "tools/upscale_figs.py":
            s = s.replace(
                '''o.append(f'<rect x="24" y="114" width="48" height="15" rx="7.5" fill="rgba(251,113,133,0.16)" stroke="rgba(251,113,133,0.45)" stroke-width="0.9"/>')
    o.append(f'<text x="48" y="124.5" font-size="8.2" text-anchor="middle" fill="{W}" class="m">00:00</text>')''',
                '''o.append(f'<rect x="18" y="114" width="60" height="15" rx="7.5" fill="rgba(251,113,133,0.16)" stroke="rgba(251,113,133,0.48)" stroke-width="0.9"/>')
    o.append(f'<text x="48" y="124.5" font-size="8.0" text-anchor="middle" fill="{W}" class="m" data-call-timer>00:00</text>')'''
            )
            # Ensure light-mode contrast on gradient pill text ("Your site" / "3") uses #ffffff
            s = s.replace('fill="#0b0d17" data-i18n="f_loc_you"', 'fill="#ffffff" data-i18n="f_loc_you"')
            s = s.replace('cap(166, 29.5, "3", size=9.5, fill="#0b0d17"', 'cap(166, 29.5, "3", size=9.5, fill="#ffffff"')
        write(rel, s)
    print("PATCHED SVG GENERATORS FOR LIGHT/DARK & CALL TIMER")


# -----------------------------------------------------------------------------
# 2. Upscale all 5 Cybersecurity .sec__glyph icons in index.html
# -----------------------------------------------------------------------------
def build_sec_glyphs():
    defs_tpl = (
        '<defs>'
        '<linearGradient id="{p}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c5cfc"/><stop offset="1" stop-color="#38bdf8"/></linearGradient>'
        '<linearGradient id="{p}gt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="#2dd4bf"/></linearGradient>'
        '<linearGradient id="{p}c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--svg-card-top)" stop-opacity="0.95"/><stop offset="1" stop-color="var(--svg-card-bot)" stop-opacity="0.95"/></linearGradient>'
        '</defs>'
    )
    frame = '<rect x="1.5" y="1.5" width="45" height="33" rx="8" fill="url(#{p}c)" stroke="{st}" stroke-width="1.2"/>'

    # 1. Your systems: server/app window stack with glowing cyan status nodes
    g1 = (
        '<svg class="sec__glyph" viewBox="0 0 48 36" aria-hidden="true" focusable="false">'
        + defs_tpl.format(p="sg1_")
        + frame.format(p="sg1_", st="rgba(56,189,248,0.45)")
        + '<line x1="1.5" y1="11" x2="46.5" y2="11" stroke="var(--line-2)" stroke-width="0.9"/>'
        + '<circle cx="8" cy="6.2" r="1.6" fill="#38bdf8"/><circle cx="13.5" cy="6.2" r="1.6" fill="#7c5cfc"/>'
        + '<rect x="8" y="15.5" width="14" height="13" rx="3" fill="rgba(56,189,248,0.14)" stroke="#38bdf8" stroke-width="1.1"/>'
        + '<rect x="26" y="15.5" width="14" height="5.5" rx="2" fill="rgba(124,92,252,0.16)" stroke="#7c5cfc" stroke-width="1"/>'
        + '<rect x="26" y="23" width="14" height="5.5" rx="2" fill="rgba(45,212,191,0.14)" stroke="#2dd4bf" stroke-width="1"/>'
        + '<circle cx="15" cy="22" r="2.2" fill="#38bdf8"><animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/></circle>'
        + '</svg>'
    )

    # 2. Bot swarm: 4 autonomous probes streaming animated scan beams into central target
    g2 = (
        '<svg class="sec__glyph" viewBox="0 0 48 36" aria-hidden="true" focusable="false">'
        + defs_tpl.format(p="sg2_")
        + frame.format(p="sg2_", st="rgba(124,92,252,0.48)")
        + '<path d="M11 10 L31 18 M11 18 L31 18 M11 26 L31 18" stroke="url(#sg2_g)" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="2 2"/>'
        + '<circle cx="10" cy="10" r="2.5" fill="rgba(56,189,248,0.22)" stroke="#38bdf8" stroke-width="1.2"/>'
        + '<circle cx="10" cy="18" r="2.5" fill="rgba(124,92,252,0.22)" stroke="#7c5cfc" stroke-width="1.2"/>'
        + '<circle cx="10" cy="26" r="2.5" fill="rgba(56,189,248,0.22)" stroke="#38bdf8" stroke-width="1.2"/>'
        + '<circle cx="33" cy="18" r="6.5" fill="rgba(124,92,252,0.16)" stroke="url(#sg2_g)" stroke-width="1.3"/>'
        + '<circle cx="33" cy="18" r="2.6" fill="#7c5cfc"><animate attributeName="r" values="2.2;3.6;2.2" dur="2.2s" repeatCount="indefinite"/></circle>'
        + '</svg>'
    )

    # 3. Findings: radar scan grid detecting pulsing coral vulnerability pin
    g3 = (
        '<svg class="sec__glyph" viewBox="0 0 48 36" aria-hidden="true" focusable="false">'
        + defs_tpl.format(p="sg3_")
        + frame.format(p="sg3_", st="rgba(251,113,133,0.48)")
        + '<circle cx="24" cy="18" r="10.5" fill="none" stroke="var(--line-2)" stroke-width="1" stroke-dasharray="2 2"/>'
        + '<circle cx="24" cy="18" r="5.5" fill="rgba(251,113,133,0.14)" stroke="#fb7185" stroke-width="1.2"/>'
        + '<path d="M24 5.5 V9 M24 27 V30.5 M11.5 18 H15 M33 18 H36.5" stroke="var(--text-3)" stroke-width="1.1" stroke-linecap="round"/>'
        + '<circle cx="24" cy="18" r="2.4" fill="#fb7185"><animate attributeName="r" values="2.0;3.6;2.0" dur="2s" repeatCount="indefinite"/></circle>'
        + '</svg>'
    )

    # 4. Written report: crisp dossier with severity color bars
    g4 = (
        '<svg class="sec__glyph" viewBox="0 0 48 36" aria-hidden="true" focusable="false">'
        + defs_tpl.format(p="sg4_")
        + frame.format(p="sg4_", st="rgba(168,144,255,0.46)")
        + '<path d="M14 7h14l6 6v16H14z" fill="rgba(124,92,252,0.10)" stroke="url(#sg4_g)" stroke-width="1.2" stroke-linejoin="round"/>'
        + '<path d="M28 7v6h6" fill="none" stroke="#38bdf8" stroke-width="1.1" stroke-linejoin="round"/>'
        + '<line x1="18" y1="16.5" x2="29" y2="16.5" stroke="#fb7185" stroke-width="1.8" stroke-linecap="round"/>'
        + '<line x1="18" y1="21" x2="27" y2="21" stroke="#a890ff" stroke-width="1.8" stroke-linecap="round"/>'
        + '<line x1="18" y1="25.5" x2="24" y2="25.5" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/>'
        + '</svg>'
    )

    # 5. Fixes: cosmic security shield sealed with glowing emerald-teal check
    g5 = (
        '<svg class="sec__glyph" viewBox="0 0 48 36" aria-hidden="true" focusable="false">'
        + defs_tpl.format(p="sg5_")
        + frame.format(p="sg5_", st="rgba(45,212,191,0.52)")
        + '<path d="M24 6.5 L34.5 10.5 V18.5 C34.5 24.5 29.8 28.4 24 30.2 C18.2 28.4 13.5 24.5 13.5 18.5 V10.5 Z" fill="rgba(45,212,191,0.16)" stroke="url(#sg5_gt)" stroke-width="1.4" stroke-linejoin="round"/>'
        + '<path d="M19.5 18.5 l3.2 3.2 6.2-6.6" fill="none" stroke="#2dd4bf" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        + '</svg>'
    )
    return [g1, g2, g3, g4, g5]


def patch_index_security_and_fit():
    h = read("index.html")

    # 1. Replace the 5 .sec__glyph SVGs inside <ol class="sec__flow">
    glyphs = build_sec_glyphs()
    m_flow = re.search(r'<ol class="sec__flow">.*?</ol>', h, re.S)
    assert m_flow, "sec__flow not found"
    flow_seg = m_flow.group(0)
    idx = [0]

    def repl_glyph(m):
        i = idx[0]
        idx[0] += 1
        return glyphs[i]

    new_flow = re.sub(r'<svg class="sec__glyph"[^>]*>.*?</svg>', repl_glyph, flow_seg, flags=re.S)
    assert idx[0] == 5, f"Expected 5 sec__glyphs, found {idx[0]}"
    h = h[:m_flow.start()] + new_flow + h[m_flow.end():]

    # 2. Add data-fit attributes onto all 11 .scard elements so filtering works on the real cards
    fit_map = {
        "home-svc-missed-call": "trades",
        "home-svc-local": "trades",
        "home-svc-marketing": "trades teams",
        "home-svc-workflow": "trades teams",
        "home-svc-agents": "teams ai",
        "home-svc-digital": "teams ai",
        "home-svc-pipelines": "teams ai",
        "home-svc-cost": "ai",
        "home-svc-hosting": "trades teams ai",
        "home-svc-products": "ai",
        "home-svc-security": "teams ai",
    }
    for sid, fit_val in fit_map.items():
        pat = rf'(<article class="scard[^"]*" id="{sid}" data-cat="g\d+")(?:\s+data-fit="[^"]*")?(>)'
        h, n = re.subn(pat, rf'\1 data-fit="{fit_val}"\2', h, count=1)
        assert n == 1, f"Failed to add data-fit to {sid}"

    # 3. Make .card__pick button markup clearer with inline filter icon + clearer copy
    filter_ico = '<svg class="card__pick-ico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>'
    for group in ("trades", "teams", "ai"):
        old_btn = rf'<button class="card__pick" type="button" data-fit-pick="{group}" aria-pressed="false">.*?</button>'
        new_btn = (
            f'<button class="card__pick" type="button" data-fit-pick="{group}" aria-pressed="false">'
            f'{filter_ico}'
            f'<span data-i18n="pick_show">Filter services for this group</span>'
            f'<span data-i18n="pick_all">Filtered · Show all 11</span>'
            f'</button>'
        )
        h, n = re.subn(old_btn, new_btn, h, count=1)
        assert n == 1, f"card__pick for {group} not found"

    write("index.html", h)
    print("PATCHED index.html: 5 #security glyphs, 11 scard data-fit attrs, 3 clear .card__pick buttons")


# -----------------------------------------------------------------------------
# 3. Update assets/i18n.js with clearer Danish filter button labels
# -----------------------------------------------------------------------------
def patch_i18n():
    s = read("assets/i18n.js")
    s = re.sub(r'"pick_show"\s*:\s*"[^"]*"', '"pick_show": "Filtrér løsninger til denne type"', s)
    s = re.sub(r'"pick_all"\s*:\s*"[^"]*"', '"pick_all": "Filtreret · Vis alle 11"', s)
    write("assets/i18n.js", s)
    print("PATCHED assets/i18n.js filter labels")


# -----------------------------------------------------------------------------
# 4. Update assets/app.js: default dark theme + bn:theme event + working initFit + initCallTimer
# -----------------------------------------------------------------------------
def patch_app_js():
    s = read("assets/app.js")

    # a) applyTheme: emit bn:theme + proper cosmic theme-color meta
    old_apply = '''  function applyTheme(theme) {
    var dark = theme !== "light";
    root.setAttribute("data-theme", dark ? "dark" : "light");
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", dark ? "#0c0c0b" : "#f1f0ed");
    var btn = document.getElementById("themeToggle");
    if (btn) btn.setAttribute("aria-label", themeLabel(dark));
    try { localStorage.setItem(THEME_KEY, dark ? "dark" : "light"); } catch (e) {}
  }

  function initTheme() {
    var stored = null;
    try { stored = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (!stored) stored = "light";
    applyTheme(stored);'''
    new_apply = '''  function applyTheme(theme) {
    var dark = theme !== "light";
    root.setAttribute("data-theme", dark ? "dark" : "light");
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", dark ? "#0b0d17" : "#f5f6fb");
    var btn = document.getElementById("themeToggle");
    if (btn) btn.setAttribute("aria-label", themeLabel(dark));
    try { localStorage.setItem(THEME_KEY, dark ? "dark" : "light"); } catch (e) {}
    try { window.dispatchEvent(new Event("bn:theme")); } catch (e) {}
  }

  function initTheme() {
    var stored = null;
    try { stored = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (!stored) stored = "dark";
    applyTheme(stored);'''
    assert old_apply in s, "applyTheme/initTheme anchor not found in app.js"
    s = s.replace(old_apply, new_apply, 1)

    # b) initFit: filter .scard[data-fit] AND .dir__row[data-fit], plus smooth scroll to #services on filter ON
    old_fit = '''    var rows = document.querySelectorAll(".dir__row[data-fit]");'''
    new_fit = '''    var rows = document.querySelectorAll(".scard[data-fit], .dir__row[data-fit]");'''
    assert old_fit in s, "initFit rows query not found in app.js"
    s = s.replace(old_fit, new_fit, 1)

    old_pick_click = '''      p.addEventListener("click", function () {
        var value = p.getAttribute("data-fit-pick");
        apply(current === value ? null : value);
      });'''
    new_pick_click = '''      p.addEventListener("click", function () {
        var value = p.getAttribute("data-fit-pick");
        var next = current === value ? null : value;
        apply(next);
        if (next && note) {
          note.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      });'''
    assert old_pick_click in s, "initFit click handler not found in app.js"
    s = s.replace(old_pick_click, new_pick_click, 1)

    # c) Zero-cookie live session timer Easter egg (00:00 -> 99:59:59) in pure memory
    if "initCallTimer" not in s:
        timer_code = '''
  /* ---------------- missed-call session timer (zero-cookie Easter egg) ---------------- */
  function initCallTimer() {
    var els = document.querySelectorAll("[data-call-timer]");
    if (!els.length) return;
    var start = Date.now();
    var MAX_SEC = 99 * 3600 + 59 * 60 + 59;
    function pad(n) { return n < 10 ? "0" + n : String(n); }
    function tick() {
      var sec = Math.min(MAX_SEC, Math.floor((Date.now() - start) / 1000));
      var h = Math.floor(sec / 3600);
      var m = Math.floor((sec % 3600) / 60);
      var sc = sec % 60;
      var txt = h > 0 ? (pad(h) + ":" + pad(m) + ":" + pad(sc)) : (pad(m) + ":" + pad(sc));
      els.forEach(function (el) { el.textContent = txt; });
    }
    tick();
    setInterval(tick, 1000);
  }
'''
        s = s.replace("  function initStatus()", timer_code + "\n  function initStatus()", 1)
        s = s.replace("    initStatus();\n", "    initStatus();\n    initCallTimer();\n", 1)

    write("assets/app.js", s)
    print("PATCHED assets/app.js: default dark + bn:theme + working scard filter + live call timer")


# -----------------------------------------------------------------------------
# 5. Make assets/quantum-waves.js Light & Dark theme-aware
# -----------------------------------------------------------------------------
def patch_quantum_waves():
    s = read("assets/quantum-waves.js")
    if "function isLight()" in s:
        print("quantum-waves.js already theme-aware")
        return

    old_head = '''  const BG_R = 11, BG_G = 13, BG_B = 23; // #0b0d17
  const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function sampleCosmic(val, phaseNorm, gain, mix) {
    const g = Math.max(0, Math.min(1, val * gain));
    const pBias = Math.max(0, Math.min(1, mix + 0.42 * phaseNorm));
    const rBase = 124 * (1 - pBias) + 56 * pBias;
    const gBase = 92 * (1 - pBias) + 189 * pBias;
    const bBase = 252 * (1 - pBias) + 248 * pBias;
    const glow = Math.pow(g, 1.35);
    const core = Math.pow(g, 3.0) * 180;

    return [
      Math.min(255, BG_R + rBase * glow + core),
      Math.min(255, BG_G + gBase * glow + core),
      Math.min(255, BG_B + bBase * glow + core)
    ];
  }'''

    new_head = '''  const BG_R = 11, BG_G = 13, BG_B = 23; // #0b0d17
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
      const a = Math.min(0.62, glow * 0.56);
      return [
        Math.max(0, Math.round(LBG_R + (rBase - LBG_R) * a)),
        Math.max(0, Math.round(LBG_G + (gBase - LBG_G) * a)),
        Math.max(0, Math.round(LBG_B + (bBase - LBG_B) * a))
      ];
    }
    const core = Math.pow(g, 3.0) * 180;

    return [
      Math.min(255, BG_R + rBase * glow + core),
      Math.min(255, BG_G + gBase * glow + core),
      Math.min(255, BG_B + bBase * glow + core)
    ];
  }'''
    assert old_head in s, "sampleCosmic anchor not found in quantum-waves.js"
    s = s.replace(old_head, new_head, 1)

    old_coh = '''          fieldData[idx++] = Math.min(255, BG_R + (124 + (56 - 124) * m) * intensity);
          fieldData[idx++] = Math.min(255, BG_G + (92 + (189 - 92) * m) * intensity);
          fieldData[idx++] = Math.min(255, BG_B + (252 + (248 - 252) * m) * intensity);'''
    new_coh = '''          if (isLight()) {
            const a = Math.min(0.55, intensity * 0.52);
            const rB = 104 + (2 - 104) * m, gB = 70 + (132 - 70) * m, bB = 240 + (199 - 240) * m;
            fieldData[idx++] = Math.round(LBG_R + (rB - LBG_R) * a);
            fieldData[idx++] = Math.round(LBG_G + (gB - LBG_G) * a);
            fieldData[idx++] = Math.round(LBG_B + (bB - LBG_B) * a);
          } else {
            fieldData[idx++] = Math.min(255, BG_R + (124 + (56 - 124) * m) * intensity);
            fieldData[idx++] = Math.min(255, BG_G + (92 + (189 - 92) * m) * intensity);
            fieldData[idx++] = Math.min(255, BG_B + (252 + (248 - 252) * m) * intensity);
          }'''
    assert old_coh in s, "coherent color anchor not found in quantum-waves.js"
    s = s.replace(old_coh, new_coh, 1)

    s = s.replace("ctx.fillStyle = '#0b0d17';", "ctx.fillStyle = isLight() ? '#f5f6fb' : '#0b0d17';")
    write("assets/quantum-waves.js", s)
    print("PATCHED assets/quantum-waves.js for instant Light & Dark wave rendering")


# -----------------------------------------------------------------------------
# 6. Update assets/theme-cosmic.css: restore #themeToggle, full Light Mode,
#    crisp .card__pick buttons, .dir__filter bar, .scard filter states, .sec__glyph
# -----------------------------------------------------------------------------
def patch_theme_css():
    s = read("assets/theme-cosmic.css")

    # Replace top :root block so [data-theme="light"] is NOT overridden by dark tokens
    old_root = ''':root,
[data-theme="light"],
[data-theme="dark"] {'''
    new_root = ''':root,
[data-theme="dark"] {
  --svg-card-top: #1b2144;
  --svg-card-bot: #0f1329;
  --svg-rim: rgba(255, 255, 255, 0.22);
  --svg-stroke: rgba(233, 236, 245, 0.16);'''
    assert old_root in s, "root theme selector not found in theme-cosmic.css"
    s = s.replace(old_root, new_root, 1)

    # Unhide #themeToggle!
    old_hide = '''/* The wave engine paints on #0b0d17, so this preview has one theme only.
   The toggle would switch tokens that are overridden anyway, i.e. do nothing. */
#themeToggle {
  display: none;
}'''
    new_show = '''/* Light/Dark theme toggle visible and styled for cosmic theme */
#themeToggle {
  display: inline-grid;
  border-radius: 999px;
}'''
    assert old_hide in s, "#themeToggle hide rule not found in theme-cosmic.css"
    s = s.replace(old_hide, new_show, 1)

    marker = "/* Light mode + Filter Buttons + Security Glyphs (2026-12-22) */"
    if marker not in s:
        s = s.rstrip() + """

/* Light mode + Filter Buttons + Security Glyphs (2026-12-22) */

[data-theme="light"] {
  --bg: #f5f6fb;
  --bg-2: #ffffff;
  --bg-3: #eaedf7;
  --surface: #ffffff;
  --line: rgba(16, 20, 40, 0.10);
  --line-2: rgba(16, 20, 40, 0.20);
  --text: #101428;
  --text-2: #434c68;
  --text-3: #687391;
  --accent: #6846f0;
  --accent-soft: rgba(104, 70, 240, 0.12);
  --accent-text: #5632e0;
  --accent-ink: #ffffff;
  --ok: #0284c7;
  --shadow: 0 18px 42px -22px rgba(16, 20, 40, 0.18);
  --c-g1: #6846f0;
  --c-g2: #0284c7;
  --c-g3: #4f46e5;
  --c-g4: #0d9488;
  --c-g5: #7c3aed;
  --svg-card-top: #ffffff;
  --svg-card-bot: #eef2fb;
  --svg-rim: rgba(255, 255, 255, 0.95);
  --svg-stroke: rgba(16, 20, 40, 0.16);
  color-scheme: light;
}

[data-theme="light"] .header {
  background: rgba(245, 246, 251, 0.84);
  border-bottom-color: rgba(16, 20, 40, 0.08);
}

[data-theme="light"] .card,
[data-theme="light"] .sys,
[data-theme="light"] .case__fig,
[data-theme="light"] .scard,
[data-theme="light"] .topic,
[data-theme="light"] .note {
  background: rgba(255, 255, 255, 0.82);
  border-color: rgba(16, 20, 40, 0.10);
  box-shadow: 0 12px 32px -20px rgba(16, 20, 40, 0.16);
}

[data-theme="light"] .btn--primary {
  background: linear-gradient(180deg, #7c5cfc 0%, #5b38e6 100%);
  color: #ffffff;
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.35) inset,
              0 12px 28px -12px rgba(104, 70, 240, 0.55);
}

[data-theme="light"] .btn--primary:hover {
  background: linear-gradient(180deg, #6d4bf5 0%, #4e2dd6 100%);
  color: #ffffff;
}

[data-theme="light"] .btn--ghost {
  border-color: rgba(16, 20, 40, 0.24);
  background: rgba(255, 255, 255, 0.72);
  color: #101428;
}

[data-theme="light"] .btn--ghost:hover {
  border-color: var(--accent);
  background: rgba(104, 70, 240, 0.08);
  color: var(--accent-text);
}

[data-theme="light"] .q-pause {
  background: rgba(255, 255, 255, 0.88);
  border-color: rgba(16, 20, 40, 0.16);
  color: #434c68;
}

[data-theme="light"] .mobile {
  background: rgba(245, 246, 251, 0.96);
}

/* Clear, unmistakable .card__pick filter toggle button */
.card__pick {
  margin-top: auto;
  padding: 10px 15px;
  min-height: 40px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  border-radius: 9px;
  border: 1px solid rgba(168, 144, 255, 0.34);
  background: rgba(124, 92, 252, 0.10);
  color: var(--text);
  font-family: var(--mono);
  font-size: 0.76rem;
  font-weight: 500;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  cursor: pointer;
  transition: transform 0.18s var(--ease), background 0.18s var(--ease), border-color 0.18s var(--ease), box-shadow 0.18s var(--ease);
}

.card__pick:hover {
  transform: translateY(-1px);
  border-color: var(--accent-text);
  background: rgba(124, 92, 252, 0.20);
  box-shadow: 0 10px 24px -14px rgba(124, 92, 252, 0.65);
}

.card__pick[aria-pressed="true"] {
  border-color: var(--ok);
  background: linear-gradient(135deg, rgba(124, 92, 252, 0.26), rgba(56, 189, 248, 0.20));
  color: var(--text);
  box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.30), 0 10px 26px -12px rgba(56, 189, 248, 0.55);
}

.card__pick-ico {
  flex: none;
  color: var(--accent-text);
}

.card__pick[aria-pressed="true"] .card__pick-ico {
  color: var(--ok);
}

/* Active filter banner above #services & scard match/dim states */
.dir__filter {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 14px;
  margin: 0 0 22px;
  padding: 12px 16px;
  border-radius: 10px;
  border: 1px solid rgba(56, 189, 248, 0.42);
  background: linear-gradient(135deg, rgba(124, 92, 252, 0.14), rgba(56, 189, 248, 0.10));
  font-size: 0.92rem;
  color: var(--text);
}

.dir__filter[hidden] {
  display: none;
}

.dir__reset {
  margin-left: auto;
  padding: 6px 13px;
  border-radius: 7px;
  border: 1px solid var(--line-2);
  background: var(--surface);
  color: var(--text);
  font-family: var(--mono);
  font-size: 0.74rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  cursor: pointer;
}

.dir__reset:hover {
  border-color: var(--accent-text);
  color: var(--accent-text);
}

.scard {
  transition: opacity 0.24s var(--ease), filter 0.24s var(--ease), border-color 0.24s var(--ease), box-shadow 0.24s var(--ease);
}

.scard.is-dim {
  opacity: 0.28;
  filter: saturate(0.45);
}

.scard.is-dim:hover {
  opacity: 0.78;
  filter: none;
}

.scard.is-match {
  border-color: rgba(124, 92, 252, 0.58) !important;
  box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.22), 0 16px 36px -20px rgba(124, 92, 252, 0.6);
}

/* Upscaled 48x36 #security flow glyphs */
.sec__glyph {
  width: 48px !important;
  height: 36px !important;
}

@media (min-width: 900px) {
  .sec__step:not(:last-child)::after {
    top: 18px !important;
  }
  .sec__step:not(:last-child)::before {
    top: 14px !important;
  }
}
"""
    write("assets/theme-cosmic.css", s)
    print("PATCHED assets/theme-cosmic.css: Light mode + clear filter buttons + #security glyphs")


def bump_versions():
    for f in HTML_PAGES:
        h = read(f)
        for asset in ("theme-cosmic.css", "app.js", "i18n.js", "quantum-waves.js"):
            esc = re.escape(asset)
            h = re.sub(rf'assets/{esc}(?:\?v=[0-9a-zA-Z]+)?', f'assets/{asset}?v=20261222i', h)
        write(f, h)
    print("BUMPED asset cache-busters to ?v=20261222i on all 5 pages")


if __name__ == "__main__":
    patch_svg_generators()
    patch_index_security_and_fit()
    patch_i18n()
    patch_app_js()
    patch_quantum_waves()
    patch_theme_css()
    bump_versions()
