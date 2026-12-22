/* BasedNode — theme, language, navigation, reveal.
   No dependencies, no tracking, no cookies. Language and theme live in
   localStorage on the reader's own device. */

(function () {
  "use strict";

  var LANG_KEY = "bn-lang";
  var THEME_KEY = "bn-theme";
  var root = document.documentElement;
  root.classList.add("reveal-ready");

  /* ---------------- theme ---------------- */

  function themeLabel(dark) {
    var da = (root.getAttribute("lang") || "en").indexOf("da") === 0;
    var t = (dict().da || {});
    if (da) return dark ? (t.theme_to_light || "Skift til lys tilstand") : (t.theme_to_dark || "Skift til mørk tilstand");
    return dark ? "Switch to light mode" : "Switch to dark mode";
  }

  function applyTheme(theme) {
    var dark = theme !== "light";
    root.classList.add("theme-switching");
    root.setAttribute("data-theme", dark ? "dark" : "light");
    void root.offsetHeight;
    requestAnimationFrame(function () { root.classList.remove("theme-switching"); });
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
    applyTheme(stored);
    var btn = document.getElementById("themeToggle");
    if (btn) btn.addEventListener("click", function () {
      applyTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });
  }

  /* ---------------- language ----------------
     English is the authored HTML. Danish comes from i18n.js, keyed by
     page. The first English text is cached so switching back restores it
     exactly, including any inline markup-free formatting. */

  var originals = new Map();

  function dict() {
    var all = window.BN_I18N || {};
    var page = document.body.getAttribute("data-page") || "home";
    return all[page] || {};
  }

  function remember(el) {
    if (!originals.has(el)) originals.set(el, el.textContent);
    return originals.get(el);
  }

  function applyLang(lang) {
    var da = lang === "da";
    var t = da ? (dict().da || {}) : {};

    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var en = remember(el);
      var key = el.getAttribute("data-i18n");
      el.textContent = da && t[key] !== undefined ? t[key] : en;
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-placeholder");
      if (!el.hasAttribute("data-en-placeholder")) el.setAttribute("data-en-placeholder", el.getAttribute("placeholder") || "");
      el.setAttribute("placeholder", da && t[key] !== undefined ? t[key] : el.getAttribute("data-en-placeholder"));
    });

    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-aria");
      if (!el.hasAttribute("data-en-aria")) el.setAttribute("data-en-aria", el.getAttribute("aria-label") || "");
      el.setAttribute("aria-label", da && t[key] !== undefined ? t[key] : el.getAttribute("data-en-aria"));
    });

    document.querySelectorAll("[data-mail-subject]").forEach(function (el) {
      var key = el.getAttribute("data-mail-subject");
      if (!el.hasAttribute("data-en-subject")) {
        var m = (el.getAttribute("href") || "").match(/[?&]subject=([^&]*)/);
        el.setAttribute("data-en-subject", m ? decodeURIComponent(m[1]) : "");
      }
      var subject = (da && t[key]) || el.getAttribute("data-en-subject") || "";
      var base = "mailto:omar@basednode.xyz";
      el.setAttribute("href", subject ? base + "?subject=" + encodeURIComponent(subject) : base);
    });

    var title = document.querySelector("title");
    if (title) {
      if (!title.hasAttribute("data-en")) title.setAttribute("data-en", title.textContent);
      title.textContent = da && t._title ? t._title : title.getAttribute("data-en");
    }
    var desc = document.querySelector('meta[name="description"]');
    if (desc) {
      if (!desc.hasAttribute("data-en")) desc.setAttribute("data-en", desc.getAttribute("content") || "");
      desc.setAttribute("content", da && t._desc ? t._desc : desc.getAttribute("data-en"));
    }

    var metaTitle = da && t._title ? t._title : (title ? title.getAttribute("data-en") : "");
    var metaDesc = da && t._desc ? t._desc : (desc ? desc.getAttribute("data-en") : "");
    [["og:title", metaTitle], ["twitter:title", metaTitle], ["og:description", metaDesc], ["twitter:description", metaDesc]].forEach(function (pair) {
      var m = document.querySelector('meta[property="' + pair[0] + '"]') || document.querySelector('meta[name="' + pair[0] + '"]');
      if (!m) return;
      if (!m.hasAttribute("data-en")) m.setAttribute("data-en", m.getAttribute("content") || "");
      m.setAttribute("content", pair[1] || m.getAttribute("data-en"));
    });
    var ogLocale = document.querySelector('meta[property="og:locale"]');
    if (ogLocale) ogLocale.setAttribute("content", da ? "da_DK" : "en_DK");

    root.setAttribute("lang", da ? "da-DK" : "en");
    var toggle = document.getElementById("themeToggle");
    if (toggle) toggle.setAttribute("aria-label", themeLabel(root.getAttribute("data-theme") !== "light"));
    syncSpine();
    if (stackSync) stackSync();
    document.querySelectorAll("[data-copy]").forEach(function (b) {
      clearTimeout(b._copyTimer);
      b.removeAttribute("data-copy-state");
      if (b.hasAttribute("data-i18n")) {
        var k = b.getAttribute("data-i18n");
        b.textContent = da && t[k] !== undefined ? t[k] : remember(b);
      }
    });
    document.querySelectorAll("[data-enquiry] .enquiry__err").forEach(function (e) { e.textContent = ""; });
    document.querySelectorAll("[data-enquiry] .enquiry__field.is-invalid").forEach(function (f) { f.classList.remove("is-invalid"); });
    document.querySelectorAll("[data-lang-toggle]").forEach(function (b) {
      var active = b.getAttribute("data-lang-toggle") === (da ? "da" : "en");
      b.setAttribute("aria-pressed", active ? "true" : "false");
    });

    try { localStorage.setItem(LANG_KEY, da ? "da" : "en"); } catch (e) {}
  }

  function initLang() {
    var stored = null;
    try { stored = localStorage.getItem(LANG_KEY); } catch (e) {}
    if (!stored) stored = (navigator.language || "en").toLowerCase().indexOf("da") === 0 ? "da" : "en";
    applyLang(stored);
    document.addEventListener("click", function (e) {
      var sw = e.target.closest("[data-lang-switch]");
      if (sw) {
        var isDa = (root.getAttribute("lang") || "en").indexOf("da") === 0;
        applyLang(isDa ? "en" : "da");
        return;
      }
      var btn = e.target.closest("[data-lang-toggle]");
      if (btn) applyLang(btn.getAttribute("data-lang-toggle"));
    });
  }

  /* ---------------- hero example tabs ---------------- */

  function initSysTabs() {
    var root = document.querySelector("[data-sys]");
    if (!root) return;
    var tabs = root.querySelectorAll("[data-sys-tab]");
    var panels = root.querySelectorAll("[data-sys-panel]");
    function show(name) {
      tabs.forEach(function (t) {
        t.setAttribute("aria-selected", t.getAttribute("data-sys-tab") === name ? "true" : "false");
      });
      panels.forEach(function (p) {
        p.hidden = p.getAttribute("data-sys-panel") !== name;
      });
    }
    tabs.forEach(function (t) {
      t.addEventListener("click", function () { show(t.getAttribute("data-sys-tab")); });
    });
  }

  /* ---------------- pick your kind of business ---------------- */

  function initFit() {
    var picks = document.querySelectorAll("[data-fit-pick]");
    if (!picks.length) return;
    var rows = document.querySelectorAll(".scard[data-fit], .dir__row[data-fit]");
    var note = document.querySelector("[data-fit-note]");
    var nameEl = document.querySelector("[data-fit-name]");
    var reset = document.querySelector("[data-fit-reset]");
    var current = null;

    function apply(value) {
      current = value;
      picks.forEach(function (p) {
        p.setAttribute("aria-pressed", p.getAttribute("data-fit-pick") === value ? "true" : "false");
      });
      rows.forEach(function (r) {
        var fits = (r.getAttribute("data-fit") || "").split(" ");
        r.classList.toggle("is-dim", !!value && fits.indexOf(value) === -1);
        r.classList.toggle("is-match", !!value && fits.indexOf(value) !== -1);
      });
      if (note) note.hidden = !value;
      if (nameEl && value) {
        var pick = document.querySelector('[data-fit-pick="' + value + '"]');
        var card = pick && pick.closest ? pick.closest(".card") : null;
        var title = card ? card.querySelector(".card__title") : null;
        nameEl.textContent = title ? title.textContent : value;
      }
    }

    picks.forEach(function (p) {
      p.addEventListener("click", function () {
        var value = p.getAttribute("data-fit-pick");
        var next = current === value ? null : value;
        apply(next);
        if (next && note) {
          note.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      });
    });
    if (reset) reset.addEventListener("click", function () { apply(null); });
  }

  /* ---------------- what you already run ----------------
     Ticking a system shows what the agent would do with it and rewrites
     the offer underneath, in the reader's language. */

  var stackSync = null;

  function initStack() {
    var chips = document.querySelectorAll("[data-stack]");
    if (!chips.length) return;
    var title = document.querySelector("[data-stack-offer-title]");
    var body = document.querySelector("[data-stack-offer-body]");
    var cta = document.querySelector("[data-stack-offer-cta]");

    function ticked() {
      var out = [];
      chips.forEach(function (c) {
        if (c.getAttribute("aria-pressed") !== "true") return;
        var label = c.querySelector("[data-i18n]") || c;
        out.push(label.textContent.trim());
      });
      return out;
    }

    function join(list, and) {
      if (list.length < 2) return list.join("");
      return list.slice(0, -1).join(", ") + " " + and + " " + list[list.length - 1];
    }

    function sync() {
      chips.forEach(function (c) {
        var pressed = c.getAttribute("aria-pressed") === "true";
        var item = document.querySelector('[data-stack-item="' + c.getAttribute("data-stack") + '"]');
        if (!item) return;
        var wasHidden = item.hidden;
        item.hidden = !pressed;
        if (wasHidden && pressed) {
          item.classList.remove("is-new");
          void item.offsetWidth;
          item.classList.add("is-new");
        }
      });
      if (!title || !body) return;

      var da = (root.getAttribute("lang") || "en").indexOf("da") === 0;
      var t = dict().da || {};
      function say(key, en) { return da && t[key] !== undefined ? t[key] : en; }
      var on = ticked();
      var n = on.length;
      var names = join(on, say("int_and", "and"));
      function fill(key, en) {
        return say(key, en).replace(/\{(\w+)\}/g, function (m, k) {
          return k === "n" ? String(n) : k === "names" ? names : m;
        });
      }

      if (n === 0) {
        title.textContent = say("int_offer_none_t", "Nothing ticked yet.");
        body.textContent = say("int_offer_none_b", "Tick the systems you run, and the offer changes to match.");
      } else if (n === 1) {
        title.textContent = say("int_offer_one_t", "One agent, one system.");
        body.textContent = fill("int_offer_one_b", "It works inside {names} only. Fixed price, agreed in writing before I start.");
      } else if (n <= 3) {
        title.textContent = fill("int_offer_few_t", "One agent, {n} systems.");
        body.textContent = fill("int_offer_few_b", "It works across {names}, so nothing is copied between them by hand. Fixed price, agreed in writing before I start.");
      } else {
        title.textContent = fill("int_offer_many_t", "One agent, {n} systems.");
        body.textContent = fill("int_offer_many_b", "It works across {names}. That is a bigger build, so we agree what it may touch and what it costs, in writing, before I start.");
      }

      if (cta) {
        cta.hidden = n === 0;
        cta.textContent = n === 1 ? fill("int_offer_cta_one", "Ask about {names}") : say("int_offer_cta", "Ask about this setup");
        cta.setAttribute("href", "mailto:omar@basednode.xyz?subject=" + encodeURIComponent(fill("int_offer_subject", "Agent for {names}")));
      }
    }

    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        c.setAttribute("aria-pressed", c.getAttribute("aria-pressed") === "true" ? "false" : "true");
        sync();
      });
    });
    stackSync = sync;
    sync();
  }

  /* ---------------- section spine ---------------- */

  function spineNodes() {
    return document.querySelectorAll(".spine__node");
  }

  function syncSpine() {
    spineNodes().forEach(function (node) {
      var target = document.querySelector(node.getAttribute("href"));
      var heading = target ? target.querySelector("h1, h2") : null;
      var label = node.querySelector(".spine__label");
      if (heading && label) label.textContent = heading.textContent;
    });
  }

  function initSpine() {
    var rail = document.querySelector("[data-spine]");
    if (!rail) return;
    var sections = Array.prototype.slice.call(document.querySelectorAll("main section[id]"));
    if (!sections.length) return;

    sections.forEach(function (sec) {
      var a = document.createElement("a");
      a.className = "spine__node";
      a.href = "#" + sec.id;
      var label = document.createElement("span");
      label.className = "spine__label";
      var dot = document.createElement("span");
      dot.className = "spine__dot";
      dot.setAttribute("aria-hidden", "true");
      a.appendChild(label);
      a.appendChild(dot);
      rail.appendChild(a);
    });
    syncSpine();

    if (!("IntersectionObserver" in window)) return;
    var nodes = spineNodes();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var id = "#" + entry.target.id;
        nodes.forEach(function (n) { n.classList.toggle("is-active", n.getAttribute("href") === id); });
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    sections.forEach(function (s) { io.observe(s); });
  }

  /* ---------------- signal line ----------------
     A wire draws once, a packet travels it, and each node lights as the
     packet arrives. Played on load for the hero, on tab change, and once
     when a step list scrolls into view. */

  var SEG = 380, HOLD = 220, SETTLE = 520;
  var RUN_EASE = "cubic-bezier(0.4, 0, 0.2, 1)";

  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function runNodes(box) {
    return Array.prototype.filter.call(box.children, function (el) {
      return el.classList.contains("sys__step") || el.classList.contains("step");
    });
  }

  function playRun(box) {
    var run = box.querySelector(".run");
    if (!run) return;
    var lit = run.querySelector(".run__lit");
    var packet = run.querySelector(".run__packet");
    var nodes = runNodes(box);
    var n = nodes.length;
    if (!lit || !packet || n < 2 || !lit.animate) return;

    var beat = HOLD + SEG;
    var total = (n - 1) * beat + SETTLE;
    var wire = [{ transform: "scaleY(0)", offset: 0, easing: "linear" }];
    var travel = [{ top: "0%", offset: 0, easing: "linear" }];
    for (var i = 1; i < n; i++) {
      var from = ((i - 1) * beat + HOLD) / total;
      var to = (i * beat) / total;
      wire.push({ transform: "scaleY(" + (i - 1) / (n - 1) + ")", offset: from, easing: RUN_EASE });
      wire.push({ transform: "scaleY(" + i / (n - 1) + ")", offset: to, easing: "linear" });
      travel.push({ top: ((i - 1) / (n - 1) * 100) + "%", offset: from, easing: RUN_EASE });
      travel.push({ top: (i / (n - 1) * 100) + "%", offset: to, easing: "linear" });
    }
    wire.push({ transform: "scaleY(1)", offset: 1 });
    travel.push({ top: "100%", offset: 1 });

    var lastArrive = ((n - 1) * beat) / total;
    var fade = [
      { opacity: 0, offset: 0 },
      { opacity: 1, offset: 0.05 },
      { opacity: 1, offset: lastArrive },
      { opacity: 0, offset: 1 }
    ];

    if (box._anims) box._anims.forEach(function (a) { a.cancel(); });
    box.classList.add("is-reset");
    nodes.forEach(function (el) { el.classList.remove("is-lit"); });
    void box.offsetWidth;
    box.classList.remove("is-reset");

    box._anims = [
      lit.animate(wire, { duration: total, fill: "both" }),
      packet.animate(travel, { duration: total, fill: "both" }),
      packet.animate(fade, { duration: total, fill: "both", easing: "linear" })
    ];

    var sys = box.closest ? box.closest(".sys") : null;
    if (sys) {
      sys.classList.remove("is-working");
      void sys.offsetWidth;
      sys.classList.add("is-working");
    }

    clearTimeout(box._runTimer);
    nodes.forEach(function (el, idx) {
      setTimeout(function () { el.classList.add("is-lit"); }, idx * beat);
    });
    box._runTimer = setTimeout(function () {
      nodes.forEach(function (el) { el.classList.add("is-lit"); });
      if (sys) sys.classList.remove("is-working");
    }, total + 60);
  }

  function initRuns() {
    if (reducedMotion()) return;
    var sys = document.querySelector("[data-sys]");
    var lists = document.querySelectorAll(".steps");
    if (!sys && !lists.length) return;
    root.classList.add("is-armed");

    if (sys) {
      var first = setTimeout(function () {
        var box = sys.querySelector("[data-sys-panel]:not([hidden]) .sys__steps");
        if (box) playRun(box);
      }, 400);
      sys.querySelectorAll("[data-sys-tab]").forEach(function (tab) {
        tab.addEventListener("click", function () {
          clearTimeout(first);
          var panel = sys.querySelector('[data-sys-panel="' + tab.getAttribute("data-sys-tab") + '"]');
          var box = panel && panel.querySelector(".sys__steps");
          if (box) playRun(box);
        });
      });
    }

    if (!lists.length) return;
    if (!("IntersectionObserver" in window)) {
      lists.forEach(function (l) { playRun(l); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        playRun(entry.target);
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -22% 0px", threshold: 0.15 });
    lists.forEach(function (l) { io.observe(l); });
  }

  /* ---------------- idle ----------------
     Ambient signals start only after a few seconds without input, and stop
     the moment the reader moves again. Reduced motion is handled in the
     stylesheet, which keeps the colour-only signal and drops the rest. */

  function initIdle() {
    var timer = null;
    function wake() {
      root.classList.remove("is-idle");
      clearTimeout(timer);
      timer = setTimeout(function () {
        if (!document.hidden) root.classList.add("is-idle");
      }, 4000);
    }
    ["scroll", "pointermove", "keydown", "click", "touchstart"].forEach(function (ev) {
      window.addEventListener(ev, wake, { passive: true });
    });
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) root.classList.remove("is-idle"); else wake();
    });
    wake();
  }

  function initProgress() {
    var bar = document.querySelector("[data-progress]");
    if (!bar) return;
    function sync() {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var value = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.setProperty("--p", value.toFixed(4));
      bar.classList.toggle("is-empty", value < 0.02);
    }
    window.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync);
    sync();
  }

  function initRuleSignals() {
    var sections = Array.prototype.slice.call(
      document.querySelectorAll(".section:not(.section--plain)")
    );
    if (!sections.length) return;
    var seen = 0;
    setInterval(function () {
      if (!root.classList.contains("is-idle") || document.hidden) return;
      var onScreen = sections.filter(function (s) {
        var box = s.getBoundingClientRect();
        return box.top < window.innerHeight * 0.92 && box.bottom > 60;
      });
      if (!onScreen.length) return;
      var sec = onScreen[seen % onScreen.length];
      seen += 1;
      sec.classList.remove("is-signalling");
      void sec.offsetWidth;
      sec.classList.add("is-signalling");
      setTimeout(function () { sec.classList.remove("is-signalling"); }, 3100);
    }, 5200);
  }

  /* ---------------- status line ----------------
     Console only. Names the section the reader is in, taken from its
     own heading, so nothing has to be translated separately. */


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

  function initStatus() {
    var el = document.querySelector("[data-status-section]");
    if (!el || !("IntersectionObserver" in window)) return;
    var targets = Array.prototype.slice.call(
      document.querySelectorAll("main section[id], .pagehead")
    );
    if (!targets.length) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var heading = entry.target.querySelector("h1, h2");
        if (heading) el.textContent = heading.textContent;
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    targets.forEach(function (t) { io.observe(t); });
  }

  /* ---------------- mobile menu ---------------- */

  function initMenu() {
    var btn = document.querySelector("[data-menu-btn]");
    var menu = document.querySelector("[data-mobile-menu]");
    if (!btn || !menu) return;

    function setOpen(open) {
      menu.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      document.body.style.overflow = open ? "hidden" : "";
    }

    btn.addEventListener("click", function () {
      setOpen(btn.getAttribute("aria-expanded") !== "true");
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && btn.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        btn.focus();
      }
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth >= 1000) setOpen(false);
    });
  }

  /* ---------------- reveal ---------------- */

  function initReveal() {
    var items = document.querySelectorAll("[data-reveal]");
    if (!items.length) return;
    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced || !("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ---------------- figures ----------------
     A figure only runs its ambient packet while it is actually on screen. */

  function initFigures() {
    var figs = document.querySelectorAll(".fig");
    if (!figs.length) return;
    if (!("IntersectionObserver" in window)) {
      figs.forEach(function (f) { f.classList.add("is-inview"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle("is-inview", entry.isIntersecting);
      });
    }, { rootMargin: "0px 0px -12% 0px", threshold: 0.25 });
    figs.forEach(function (f) { io.observe(f); });
  }

  /* ---------------- copy buttons ---------------- */

  function fallbackCopy(text) {
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-9999px";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(ta);
      if (ok) resolve(); else reject(new Error("copy failed"));
    });
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(function () {
        return fallbackCopy(text);
      });
    }
    return fallbackCopy(text);
  }

  function initCopy() {
    document.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-copy]");
      if (!btn) return;
      var src = document.querySelector('[data-copy-source="' + btn.getAttribute("data-copy") + '"]');
      if (!src) return;
      var da = (root.getAttribute("lang") || "en").indexOf("da") === 0;
      var t = dict().da || {};
      var key = btn.getAttribute("data-i18n");
      function say(state) {
        var label = state === "ok" ? (da ? (t.copied || "Kopieret") : "Copied") : (da ? (t.copy_failed || "Kopiér mislykkedes") : "Copy failed");
        btn.textContent = label;
        btn.setAttribute("data-copy-state", state);
        clearTimeout(btn._copyTimer);
        btn._copyTimer = setTimeout(function () {
          btn.removeAttribute("data-copy-state");
          if (key) btn.textContent = da && t[key] !== undefined ? t[key] : remember(btn);
        }, 1600);
      }
      copyText(src.textContent).then(function () { say("ok"); }, function () { say("fail"); });
    });
  }

  /* ---------------- boot ---------------- */

  document.addEventListener("DOMContentLoaded", function () {
    initTheme();
    initLang();
    initMenu();
    initReveal();
    initCopy();
    initSysTabs();
    initFit();
    initStack();
    initSpine();
    initRuns();
    initProgress();
    initIdle();
    initFigures();
    initRuleSignals();
    initStatus();
    initCallTimer();
    var year = document.querySelector("[data-year]");
    if (year) year.textContent = String(new Date().getFullYear());
  });
})();

/* ---------------- enquiry form ----------------
   Custom cosmic inline validation (no jarring native browser tooltips),
   direct delivery via POST /api/contact (relayed to omar@basednode.xyz,
   zero cookies, zero site storage), with a mailto: fallback link. */
(function () {
  "use strict";
  var emailRe = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/;

  document.querySelectorAll("[data-enquiry]").forEach(function (form) {
    var mountedAt = Date.now();
    var statusEl = form.querySelector("[data-enq-status]");
    var submitBtn = form.querySelector(".enquiry__submit");
    var mailtoFallback = form.querySelector("[data-enq-mailto]");

    function isDa() {
      return (document.documentElement.lang || "").toLowerCase().indexOf("da") === 0;
    }

    function setFieldError(name, msg) {
      var input = form.elements[name];
      var err = form.querySelector('[data-err="' + name + '"]');
      var field = input ? input.closest(".enquiry__field") : null;
      if (field) field.classList.toggle("is-invalid", Boolean(msg));
      if (input) input.setAttribute("aria-invalid", msg ? "true" : "false");
      if (err) err.textContent = msg || "";
    }

    function clearStatus() {
      if (!statusEl) return;
      statusEl.hidden = true;
      statusEl.textContent = "";
      statusEl.className = "enquiry__status";
    }

    function showStatus(kind, msg) {
      if (!statusEl) return;
      statusEl.hidden = false;
      statusEl.className = "enquiry__status enquiry__status--" + kind;
      statusEl.textContent = msg;
    }

    function buildMailtoHref() {
      var f = form.elements;
      var da = isDa();
      var labels = da
        ? ["Navn", "Virksomhed", "E-mail", "Hvad skal forbedres"]
        : ["Name", "Company", "Email", "What should be improved"];
      var lines = [
        labels[0] + ": " + (f.name.value || ""),
        labels[1] + ": " + (f.company.value || ""),
        labels[2] + ": " + (f.email.value || ""),
        "",
        labels[3] + ":",
        f.message.value || ""
      ];
      var subject = da ? "Henvendelse fra hjemmesiden" : "Enquiry from the website";
      return "mailto:omar@basednode.xyz?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(lines.join("\n"));
    }

    if (mailtoFallback) {
      mailtoFallback.addEventListener("click", function () {
        mailtoFallback.setAttribute("href", buildMailtoHref());
      });
    }

    ["name", "email", "message"].forEach(function (fieldName) {
      var el = form.elements[fieldName];
      if (!el) return;
      el.addEventListener("input", function () {
        setFieldError(fieldName, "");
        clearStatus();
      });
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      clearStatus();
      var da = isDa();
      var f = form.elements;
      var name = (f.name.value || "").trim();
      var company = (f.company.value || "").trim();
      var email = (f.email.value || "").trim();
      var message = (f.message.value || "").trim();

      var firstBad = null;
      if (!name) {
        setFieldError("name", da ? "Skriv venligst dit navn." : "Please enter your name.");
        firstBad = firstBad || f.name;
      } else {
        setFieldError("name", "");
      }

      if (!email || !emailRe.test(email)) {
        setFieldError("email", da ? "Skriv en gyldig e-mailadresse." : "Please enter a valid email address.");
        firstBad = firstBad || f.email;
      } else {
        setFieldError("email", "");
      }

      if (message.length < 3) {
        setFieldError("message", da ? "Fortæl kort, hvad du gerne vil forbedre." : "Tell me briefly what you want improved.");
        firstBad = firstBad || f.message;
      } else {
        setFieldError("message", "");
      }

      if (firstBad) {
        firstBad.focus();
        return;
      }

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.classList.add("is-sending");
      }
      var labelSpan = submitBtn ? submitBtn.querySelector("[data-i18n='enq_send']") : null;
      var prevLabel = labelSpan ? labelSpan.textContent : "";
      if (labelSpan) labelSpan.textContent = da ? "Sender…" : "Sending…";

      fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: name,
          company: company,
          email: email,
          message: message,
          website: (f.website && f.website.value) || "",
          elapsedMs: Date.now() - mountedAt,
          page: window.location.pathname || "/",
          lang: da ? "da" : "en"
        })
      }).then(function (res) {
        return res.json().catch(function () { return { ok: false }; }).then(function (data) {
          return { ok: res.ok && data && data.ok, status: res.status, data: data };
        });
      }).then(function (result) {
        if (result.ok) {
          form.reset();
          mountedAt = Date.now();
          showStatus(
            "ok",
            da
              ? "Besked sendt til omar@basednode.xyz — jeg svarer dig inden for én arbejdsdag."
              : "Message sent to omar@basednode.xyz — I will reply within one working day."
          );
        } else if (result.status === 429) {
          showStatus(
            "err",
            da
              ? "For mange forsøg lige nu. Prøv igen om lidt, eller skriv direkte til omar@basednode.xyz."
              : "Too many attempts right now. Try again shortly, or email omar@basednode.xyz directly."
          );
        } else {
          showStatus(
            "err",
            da
              ? "Kunne ikke sende automatisk lige nu — brug linket 'eller åbn i dit mailprogram' eller skriv til omar@basednode.xyz."
              : "Could not send automatically right now — use 'or open in your mail app' below or write to omar@basednode.xyz."
          );
        }
      }).catch(function () {
        showStatus(
          "err",
          da
            ? "Netværksfejl — brug linket 'eller åbn i dit mailprogram' eller skriv direkte til omar@basednode.xyz."
            : "Network error — use 'or open in your mail app' below or email omar@basednode.xyz directly."
        );
      }).finally(function () {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.classList.remove("is-sending");
        }
        if (labelSpan) labelSpan.textContent = prevLabel || (da ? "Send besked" : "Send message");
      });
    });
  });
})();
