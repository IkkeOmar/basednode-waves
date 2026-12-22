#!/usr/bin/env python3
"""
Upgrade BasedNode site UX:
1. Homepage hero: add "Book a call" button next to "See what I build" & "Contact me"
   + understated note that during business hours (Mon-Fri 09-17) visitors can call or text directly.
2. Contact form:
   - Replace ugly native HTML5 "Udfyld dette felt." tooltip with custom cosmic inline validation (novalidate).
   - Wire form to real POST /api/contact endpoint (SMTP relay -> omar@basednode.xyz) with loading/success/fallback UX.
   - Upscale the "What happens next" + enquiry form into a cohesive cosmic glass card (Dark & Light).
   - Also place the live upgraded enquiry form on contact.html so visitors can send directly from /contact too!
3. Footer:
   - Unify ALL 5 HTML pages to a sleek, compact, balanced 3-column footer:
     Brand | Pages (Home, What I build, About me, Book a call, Contact, Privacy) | Direct (Email, Phone/SMS, LinkedIn, GitHub, Telegram).
   - Remove the bloated 11-service footer list and eliminate the near-empty index footer.
4. Keep privacy.html animations completely untouched; update privacy.html copy about the contact form relay.
"""
import json
import re
from pathlib import Path

REPO = Path("/home/omar/2026-12-20/basednode-waves")
CACHE_VER = "20261222m"

# ---------------------------------------------------------------------------
# Reusable footer SVG logo (with fixed gradientUnits="userSpaceOnUse"!)
# ---------------------------------------------------------------------------
def extract_logo_svg(index_html: str) -> str:
    m = re.search(r'<svg class="logo__mark"[\s\S]*?</svg>', index_html)
    if not m:
        raise RuntimeError("Could not find header logo SVG in index.html")
    # Remove duplicate id="bnLg" / id="bnHub" / id="bnCloud" defs inside footer SVG
    # (header SVG on the same page already defines them, just like original footer did!)
    svg = m.group(0)
    svg = re.sub(r'<defs>[\s\S]*?</defs>', '', svg, count=1)
    return svg


def build_unified_footer(logo_svg: str) -> str:
    return f"""  <footer class="footer">
    <div class="container">
      <div class="footer__grid footer__grid--unified">
        <div class="footer__brand">
          <a class="logo" href="/">{logo_svg}<span>BasedNode</span></a>
          <p class="footer__tag" data-i18n="foot_tag">I build the software that takes the repetitive work off your plate. Copenhagen.</p>
        </div>
        <div>
          <p class="footer__title" data-i18n="foot_col3">Pages</p>
          <ul class="footer__list">
            <li><a href="/" data-i18n="foot_home">Home</a></li>
            <li><a href="/services" data-i18n="nav_services">What I build</a></li>
            <li><a href="/about" data-i18n="foot_l11">About me</a></li>
            <li><a href="https://book.basednode.xyz/" target="_blank" rel="noopener noreferrer" data-i18n="foot_book">Book a call</a></li>
            <li><a href="/contact" data-i18n="foot_l12">Contact</a></li>
            <li><a href="/privacy" data-i18n="foot_privacy">Privacy</a></li>
          </ul>
        </div>
        <div>
          <p class="footer__title" data-i18n="foot_direct">Direct</p>
          <ul class="footer__list">
            <li><a href="mailto:omar@basednode.xyz">omar@basednode.xyz</a></li>
            <li><a href="tel:+4520558018">+45 20 55 80 18</a> <span class="footer__hours" data-i18n="foot_hours">(Mon–Fri 09–17)</span></li>
            <li><a href="https://linkedin.com/in/omar-jennane-576a26265" target="_blank" rel="noopener noreferrer">LinkedIn</a></li>
            <li><a href="https://github.com/IkkeOmar" target="_blank" rel="noopener noreferrer">GitHub</a></li>
            <li><a href="https://t.me/IkkeOmar" target="_blank" rel="noopener noreferrer">Telegram</a></li>
          </ul>
        </div>
      </div>
      <div class="footer__bottom">
        <span>© 2023–<span data-year>2026</span> <span data-i18n="foot_copy">Based Node</span></span>
        <span data-i18n="foot_cvr">CVR 43750194</span>
        <span class="footer__loc" data-i18n="foot_loc">Copenhagen, Denmark</span>
      </div>
    </div>
  </footer>"""


ENQUIRY_BLOCK_HTML = """        <div class="next next--panel">
          <div class="next__steps">
            <span class="next__eyebrow" data-i18n="next_eyebrow">Direct message</span>
            <h3 class="next__title" data-i18n="next_title">What happens next</h3>
            <ol class="next__list">
              <li data-i18n="next_s1">You send me three things: what is slow in your week, which systems you use today, and what it costs you while the problem stays.</li>
              <li data-i18n="next_s2">I reply within one working day and tell you whether it is a fit for me.</li>
              <li data-i18n="next_s3">If it is, we agree the scope and the price in writing before any work starts.</li>
            </ol>
            <div class="next__direct">
              <span class="next__direct-dot" aria-hidden="true"></span>
              <p><span data-i18n="next_call_pre">Prefer a quick call or text? Reach me on </span><a href="tel:+4520558018">+45 20 55 80 18</a><span data-i18n="next_call_post"> during business hours (Mon–Fri 09–17) or </span><a href="https://book.basednode.xyz/" target="_blank" rel="noopener noreferrer" data-i18n="next_book_link">book a 30-min call</a>.</p>
            </div>
          </div>
          <form class="enquiry" data-enquiry novalidate>
            <input type="text" name="website" tabindex="-1" autocomplete="off" class="enquiry__hp" aria-hidden="true">
            <label class="enquiry__field">
              <span class="enquiry__label"><span data-i18n="enq_name">Name</span> <span class="enquiry__req" aria-hidden="true">*</span></span>
              <input type="text" name="name" autocomplete="name" placeholder="Alex Jensen" data-i18n-placeholder="enq_ph_name" aria-required="true">
              <span class="enquiry__err" data-err="name" role="alert" aria-live="polite"></span>
            </label>
            <label class="enquiry__field">
              <span class="enquiry__label"><span data-i18n="enq_company">Company</span> <span class="enquiry__opt" data-i18n="enq_opt">(optional)</span></span>
              <input type="text" name="company" autocomplete="organization" placeholder="Acme ApS" data-i18n-placeholder="enq_ph_company">
            </label>
            <label class="enquiry__field enquiry__field--wide">
              <span class="enquiry__label"><span data-i18n="enq_email">Email</span> <span class="enquiry__req" aria-hidden="true">*</span></span>
              <input type="email" name="email" autocomplete="email" placeholder="alex@company.dk" data-i18n-placeholder="enq_ph_email" aria-required="true">
              <span class="enquiry__err" data-err="email" role="alert" aria-live="polite"></span>
            </label>
            <label class="enquiry__field enquiry__field--wide">
              <span class="enquiry__label"><span data-i18n="enq_msg">What should be improved?</span> <span class="enquiry__req" aria-hidden="true">*</span></span>
              <textarea name="message" rows="4" placeholder="Briefly describe what takes too much time, which tools you use today, and what you want fixed." data-i18n-placeholder="enq_ph_msg" aria-required="true"></textarea>
              <span class="enquiry__err" data-err="message" role="alert" aria-live="polite"></span>
            </label>
            <div class="enquiry__status" data-enq-status role="status" aria-live="polite" hidden></div>
            <div class="enquiry__foot">
              <div class="enquiry__actions">
                <button class="btn btn--primary btn--lg enquiry__submit" type="submit">
                  <span data-i18n="enq_send">Send message</span><span class="enquiry__arr" aria-hidden="true">→</span>
                </button>
                <a class="enquiry__mailto" href="mailto:omar@basednode.xyz?subject=Enquiry%20from%20your%20website" data-enq-mailto data-i18n="enq_fallback">or open in your mail app</a>
              </div>
              <p class="enquiry__note" data-i18n="enq_note">Sent straight to omar@basednode.xyz. Nothing is stored on this website, and no cookies are set.</p>
            </div>
          </form>
        </div>"""


def patch_html_pages():
    index_path = REPO / "index.html"
    index_html = index_path.read_text(encoding="utf-8")
    logo_svg = extract_logo_svg(index_html)
    unified_footer = build_unified_footer(logo_svg)

    # 1. Patch index.html hero CTA + direct call/SMS note
    old_hero = """          <div class="hero__actions">
            <a class="btn btn--primary btn--lg" href="#services" data-i18n="hero_cta1">See what I build</a>
            <a class="btn btn--ghost btn--lg" href="contact.html" data-i18n="hero_cta2">Contact me</a>
          </div>"""
    new_hero = """          <div class="hero__actions">
            <a class="btn btn--primary btn--lg" href="#services" data-i18n="hero_cta1">See what I build</a>
            <a class="btn btn--book btn--lg" href="https://book.basednode.xyz/" target="_blank" rel="noopener noreferrer" data-i18n="hero_cta_book">Book a call</a>
            <a class="btn btn--ghost btn--lg" href="/contact" data-i18n="hero_cta2">Contact me</a>
          </div>
          <p class="hero__callnote">
            <span class="hero__calldot" aria-hidden="true"></span>
            <span><span data-i18n="hero_call_pre">During business hours (Mon–Fri 09–17) you can also call or text </span><a href="tel:+4520558018">+45 20 55 80 18</a><span data-i18n="hero_call_post"> directly — no booking needed.</span></span>
          </p>"""
    if old_hero in index_html:
        index_html = index_html.replace(old_hero, new_hero, 1)
    else:
        assert "hero__callnote" in index_html, "Could not find .hero__actions block in index.html"

    # 2. Replace .next block in index.html with upscaled ENQUIRY_BLOCK_HTML
    index_html, n_next = re.subn(
        r'\s*<div class="next[\s\S]*?</form>\s*</div>',
        "\n" + ENQUIRY_BLOCK_HTML,
        index_html,
        count=1,
    )
    assert n_next == 1, f"Failed to replace .next form in index.html (n={n_next})"
    index_path.write_text(index_html, encoding="utf-8")

    # 3. Add live contact form section to contact.html right after pagehead (above topics)
    contact_path = REPO / "contact.html"
    contact_html = contact_path.read_text(encoding="utf-8")
    if 'data-enquiry' not in contact_html:
        form_section = (
            '\n    <section class="section section--tight" id="message">\n'
            '      <div class="container">\n'
            + ENQUIRY_BLOCK_HTML +
            '\n      </div>\n'
            '    </section>\n'
        )
        contact_html, n_c = re.subn(
            r'(</section>\s*)(<section class="section section--plain">)',
            lambda m: m.group(1) + form_section + "\n    " + m.group(2),
            contact_html,
            count=1,
        )
        assert n_c == 1, "Could not insert form section in contact.html"
        contact_path.write_text(contact_html, encoding="utf-8")

    # 4. Update all 5 HTML pages: unified footer + cache-bust app.js, i18n.js, theme-cosmic.css
    for fname in ["index.html", "services.html", "about.html", "contact.html", "privacy.html"]:
        p = REPO / fname
        txt = p.read_text(encoding="utf-8")
        txt, n_f = re.subn(r'  <footer class="footer">[\s\S]*?</footer>', lambda _: unified_footer, txt, count=1)
        assert n_f == 1, f"Failed to replace footer in {fname}"
        txt = re.sub(r'assets/i18n\.js(\?v=[0-9a-zA-Z]+)?', f'assets/i18n.js?v={CACHE_VER}', txt)
        txt = re.sub(r'assets/app\.js(\?v=[0-9a-zA-Z]+)?', f'assets/app.js?v={CACHE_VER}', txt)
        txt = re.sub(r'assets/theme-cosmic\.css(\?v=[0-9a-zA-Z]+)?', f'assets/theme-cosmic.css?v={CACHE_VER}', txt)
        p.write_text(txt, encoding="utf-8")
        print(f"Updated {fname} (unified footer + cache-busters)")


def patch_app_js():
    p = REPO / "assets/app.js"
    txt = p.read_text(encoding="utf-8")

    # 1. Add placeholder translation support inside applyLang()
    if "data-i18n-placeholder" not in txt:
        anchor = 'document.querySelectorAll("[data-i18n-aria]").forEach'
        ph_code = """document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-placeholder");
      if (!el.hasAttribute("data-en-placeholder")) el.setAttribute("data-en-placeholder", el.getAttribute("placeholder") || "");
      el.setAttribute("placeholder", da && t[key] !== undefined ? t[key] : el.getAttribute("data-en-placeholder"));
    });

    """
        assert anchor in txt, "Anchor not found in app.js"
        txt = txt.replace(anchor, ph_code + anchor, 1)

    # 2. Replace the old mailto-only enquiry handler with real API submit + custom inline validation + mailto fallback
    new_handler = r"""/* ---------------- enquiry form ----------------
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
"""

    txt, n = re.subn(
        r'/\* ---------------- enquiry form ----------------[\s\S]*$',
        lambda _: new_handler,
        txt,
        count=1,
    )
    assert n == 1, "Failed to replace enquiry handler in assets/app.js"
    p.write_text(txt, encoding="utf-8")
    print("Updated assets/app.js (placeholders, custom inline validation, live POST /api/contact)")


def patch_i18n_js():
    p = REPO / "assets/i18n.js"
    txt = p.read_text(encoding="utf-8")

    # Keys needed across ALL 5 pages (unified footer)
    footer_da = {
        "foot_home": "Forside",
        "nav_services": "Hvad jeg bygger",
        "foot_l11": "Om mig",
        "foot_book": "Book et møde",
        "foot_l12": "Kontakt",
        "foot_privacy": "Privatliv",
        "foot_direct": "Direkte",
        "foot_hours": "(man–fre 09–17)",
        "foot_loc": "København, Danmark",
        "foot_col3": "Sider",
        "foot_tag": "Jeg bygger den software, der tager det gentagne arbejde fra dig. København.",
        "foot_copy": "Based Node",
        "foot_cvr": "CVR 43750194",
    }

    # Keys for form (on home + contact)
    form_da = {
        "next_eyebrow": "Direkte besked",
        "next_title": "Hvad der sker bagefter",
        "next_s1": "Du sender mig tre ting: hvad der er langsomt i din uge, hvilke systemer I bruger i dag, og hvad det koster jer, mens problemet står der.",
        "next_s2": "Jeg svarer inden for én arbejdsdag og fortæller dig, om det er en opgave for mig.",
        "next_s3": "Hvis det er, aftaler vi omfang og pris skriftligt, inden arbejdet går i gang.",
        "next_call_pre": "Vil du hellere ringe eller skrive en SMS? Fang mig på ",
        "next_call_post": " i normal arbejdstid (man–fre 09–17) eller ",
        "next_book_link": "book en 30-min samtale",
        "enq_name": "Navn",
        "enq_company": "Virksomhed",
        "enq_opt": "(valgfrit)",
        "enq_email": "E-mail",
        "enq_msg": "Hvad skal forbedres?",
        "enq_ph_name": "Anders Jensen",
        "enq_ph_company": "Firma ApS",
        "enq_ph_email": "anders@firma.dk",
        "enq_ph_msg": "Beskriv kort, hvad der tager for meget tid, hvilke systemer I bruger i dag, og hvad du gerne vil have løst.",
        "enq_send": "Send besked",
        "enq_fallback": "eller åbn i dit mailprogram",
        "enq_note": "Sendes direkte til omar@basednode.xyz. Intet gemmes på hjemmesiden, og der sættes ingen cookies.",
    }

    # Hero keys (home only)
    hero_da = {
        "hero_cta_book": "Book et møde",
        "hero_call_pre": "I normal arbejdstid (man–fre 09–17) kan du også bare ringe eller sende en SMS på ",
        "hero_call_post": " — du behøver ikke booke først.",
    }

    # Parse JS object cleanly via node, merge keys without duplicates, re-serialize cleanly!
    import subprocess
    payload = json.dumps({"footer": footer_da, "form": form_da, "hero": hero_da}, ensure_ascii=False)
    node_script = f"""
const fs = require('fs');
const vm = require('vm');
const src = fs.readFileSync('assets/i18n.js', 'utf8');
const ctx = {{ window: {{}} }};
vm.runInNewContext(src, ctx);
const data = ctx.window.BN_I18N;
const add = {payload};

for (const page of ['home', 'services', 'about', 'contact', 'privacy']) {{
  if (!data[page] || !data[page].da) throw new Error('Missing page ' + page);
  Object.assign(data[page].da, add.footer);
}}
Object.assign(data.home.da, add.form, add.hero);
Object.assign(data.contact.da, add.form);

const out = '/* BasedNode Danish translations (EN is inline in HTML) */\\nwindow.BN_I18N = ' + JSON.stringify(data, null, 2) + ';\\n';
fs.writeFileSync('assets/i18n.js', out, 'utf8');
console.log('Rewrote assets/i18n.js cleanly with all new DA keys.');
"""
    subprocess.run(["node", "-e", node_script], cwd=REPO, check=True)


def patch_theme_css():
    p = REPO / "assets/theme-cosmic.css"
    txt = p.read_text(encoding="utf-8")

    marker = "/* === UX UPGRADE: HERO BOOK CTA, FORM PANEL, CUSTOM VALIDATION & UNIFIED FOOTER === */"
    if marker in txt:
        txt = txt[:txt.index(marker)].rstrip() + "\n"

    addition = f"""
{marker}

/* Hero Book-a-call button + direct call/SMS note */
.btn--book {{
  background: linear-gradient(135deg, rgba(124, 92, 252, 0.18), rgba(56, 189, 248, 0.16));
  border: 1px solid rgba(124, 92, 252, 0.45);
  color: var(--text);
  box-shadow: 0 0 24px rgba(124, 92, 252, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.14);
  transition: transform 0.18s var(--ease), border-color 0.2s var(--ease), box-shadow 0.2s var(--ease), background 0.2s var(--ease);
}}
.btn--book:hover {{
  transform: translateY(-1px);
  border-color: var(--ok);
  background: linear-gradient(135deg, rgba(124, 92, 252, 0.28), rgba(56, 189, 248, 0.24));
  box-shadow: 0 6px 28px rgba(56, 189, 248, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.2);
}}
[data-theme="light"] .btn--book {{
  background: linear-gradient(135deg, rgba(109, 75, 245, 0.10), rgba(14, 165, 233, 0.10));
  border-color: rgba(109, 75, 245, 0.36);
  color: var(--text);
  box-shadow: 0 2px 12px rgba(109, 75, 245, 0.10);
}}
[data-theme="light"] .btn--book:hover {{
  background: linear-gradient(135deg, rgba(109, 75, 245, 0.16), rgba(14, 165, 233, 0.16));
  border-color: #0284c7;
}}

.hero__callnote {{
  margin: 14px 0 0;
  display: inline-flex;
  align-items: flex-start;
  gap: 9px;
  max-width: 56ch;
  font-size: 0.87rem;
  line-height: 1.5;
  color: var(--text-2);
}}
.hero__calldot {{
  width: 7px;
  height: 7px;
  margin-top: 0.45em;
  border-radius: 50%;
  flex: none;
  background: var(--ok);
  box-shadow: 0 0 10px rgba(56, 189, 248, 0.8);
}}
.hero__callnote a {{
  color: var(--text);
  font-weight: 500;
  text-decoration: underline;
  text-decoration-color: rgba(56, 189, 248, 0.55);
  text-underline-offset: 3px;
  white-space: nowrap;
}}
.hero__callnote a:hover {{
  color: var(--ok);
}}

/* Tight spacing helper for contact.html form section */
.section--tight {{
  padding-block: clamp(18px, 3vw, 34px) clamp(36px, 5vw, 56px);
}}

/* Upscaled Cosmic Glass Contact / Enquiry Panel */
.next.next--panel {{
  position: relative;
  margin-top: clamp(32px, 4vw, 48px);
  padding: clamp(24px, 3.6vw, 42px);
  border-radius: 20px;
  border: 1px solid rgba(124, 92, 252, 0.28);
  background:
    radial-gradient(680px 320px at 88% 0%, rgba(56, 189, 248, 0.09), transparent 65%),
    radial-gradient(620px 340px at 0% 100%, rgba(124, 92, 252, 0.11), transparent 65%),
    linear-gradient(180deg, rgba(16, 21, 38, 0.86), rgba(11, 14, 26, 0.92));
  box-shadow:
    0 24px 60px rgba(3, 5, 14, 0.52),
    inset 0 1px 0 rgba(255, 255, 255, 0.12);
  display: grid;
  gap: clamp(26px, 4vw, 48px);
  align-items: start;
}}
#message .next.next--panel {{
  margin-top: 0;
}}
@media (min-width: 900px) {{
  .next.next--panel {{
    grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.15fr);
  }}
}}
[data-theme="light"] .next.next--panel {{
  border-color: rgba(109, 75, 245, 0.22);
  background:
    radial-gradient(640px 280px at 90% 0%, rgba(14, 165, 233, 0.07), transparent 65%),
    radial-gradient(540px 300px at 0% 100%, rgba(109, 75, 245, 0.07), transparent 65%),
    linear-gradient(180deg, #ffffff, #f8f7fc);
  box-shadow:
    0 18px 44px rgba(15, 23, 42, 0.07),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
}}

.next__eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--mono);
  font-size: 0.72rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--ok);
  margin-bottom: 10px;
}}
.next__eyebrow::before {{
  content: "";
  width: 18px;
  height: 1.5px;
  background: linear-gradient(90deg, var(--accent), var(--ok));
  border-radius: 2px;
}}
.next--panel .next__title {{
  font-size: clamp(1.22rem, 1.9vw, 1.48rem);
  letter-spacing: -0.02em;
  margin: 0 0 18px;
  color: var(--text);
}}
.next--panel .next__list {{
  list-style: none;
  counter-reset: bn-step;
  display: grid;
  gap: 16px;
  margin: 0;
  padding: 0;
}}
.next--panel .next__list li {{
  counter-increment: bn-step;
  position: relative;
  padding-left: 40px;
  color: var(--text-2);
  font-size: 0.94rem;
  line-height: 1.55;
}}
.next--panel .next__list li::before {{
  content: "0" counter(bn-step);
  position: absolute;
  left: 0;
  top: 0.1em;
  width: 28px;
  height: 28px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  font-family: var(--mono);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--ok);
  background: rgba(124, 92, 252, 0.14);
  border: 1px solid rgba(124, 92, 252, 0.34);
}}
[data-theme="light"] .next--panel .next__list li::before {{
  color: #5b3df0;
  background: rgba(109, 75, 245, 0.10);
  border-color: rgba(109, 75, 245, 0.25);
}}

.next__direct {{
  margin-top: 24px;
  padding: 14px 16px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.025);
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 0.86rem;
  line-height: 1.5;
  color: var(--text-2);
}}
[data-theme="light"] .next__direct {{
  background: rgba(109, 75, 245, 0.04);
}}
.next__direct p {{ margin: 0; }}
.next__direct a {{
  color: var(--text);
  font-weight: 500;
  text-decoration: underline;
  text-decoration-color: rgba(56, 189, 248, 0.55);
  text-underline-offset: 3px;
}}
.next__direct a:hover {{ color: var(--ok); }}
.next__direct-dot {{
  width: 7px;
  height: 7px;
  margin-top: 0.45em;
  border-radius: 50%;
  flex: none;
  background: var(--ok);
  box-shadow: 0 0 8px rgba(56, 189, 248, 0.75);
}}

/* Refined Form Inputs & Custom Inline Validation */
.next--panel .enquiry {{
  display: grid;
  gap: 16px;
}}
@media (min-width: 560px) {{
  .next--panel .enquiry {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }}
  .next--panel .enquiry__field--wide,
  .next--panel .enquiry__status,
  .next--panel .enquiry__foot {{
    grid-column: 1 / -1;
  }}
}}
.enquiry__hp {{
  position: absolute !important;
  left: -9999px !important;
  width: 1px !important;
  height: 1px !important;
  opacity: 0 !important;
  pointer-events: none !important;
}}
.next--panel .enquiry__field {{
  display: grid;
  gap: 7px;
  align-content: start;
}}
.enquiry__label {{
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.83rem;
  font-weight: 500;
  color: var(--text);
  letter-spacing: 0.01em;
}}
.enquiry__req {{
  color: var(--ok);
  font-weight: 600;
}}
.enquiry__opt {{
  color: var(--text-3);
  font-weight: 400;
  font-size: 0.78rem;
}}
.next--panel .enquiry input,
.next--panel .enquiry textarea {{
  width: 100%;
  padding: 12px 14px;
  border-radius: 11px;
  border: 1px solid rgba(148, 163, 184, 0.24);
  background: rgba(8, 11, 22, 0.72);
  color: var(--text);
  font: inherit;
  font-size: 0.94rem;
  line-height: 1.45;
  transition: border-color 0.18s var(--ease), box-shadow 0.18s var(--ease), background 0.18s var(--ease);
}}
.next--panel .enquiry input::placeholder,
.next--panel .enquiry textarea::placeholder {{
  color: var(--text-3);
  opacity: 0.82;
}}
.next--panel .enquiry input:hover,
.next--panel .enquiry textarea:hover {{
  border-color: rgba(124, 92, 252, 0.45);
}}
.next--panel .enquiry input:focus,
.next--panel .enquiry textarea:focus {{
  outline: none;
  border-color: var(--accent);
  background: rgba(10, 14, 28, 0.92);
  box-shadow: 0 0 0 3px rgba(124, 92, 252, 0.22), 0 0 18px rgba(56, 189, 248, 0.12);
}}
[data-theme="light"] .next--panel .enquiry input,
[data-theme="light"] .next--panel .enquiry textarea {{
  background: #ffffff;
  border-color: rgba(15, 23, 42, 0.16);
  color: var(--text);
}}
[data-theme="light"] .next--panel .enquiry input:focus,
[data-theme="light"] .next--panel .enquiry textarea:focus {{
  background: #ffffff;
  border-color: #6d4bf5;
  box-shadow: 0 0 0 3px rgba(109, 75, 245, 0.16);
}}

/* Custom inline validation state (replaces ugly native tooltip) */
.enquiry__field.is-invalid input,
.enquiry__field.is-invalid textarea {{
  border-color: #fb7185 !important;
  box-shadow: 0 0 0 3px rgba(251, 113, 133, 0.18) !important;
}}
.enquiry__err {{
  min-height: 0;
  font-size: 0.8rem;
  line-height: 1.35;
  color: #fda4af;
}}
[data-theme="light"] .enquiry__err {{
  color: #be123c;
}}
.enquiry__err:empty {{
  display: none;
}}

/* Submit row + feedback banner */
.enquiry__foot {{
  display: grid;
  gap: 12px;
  margin-top: 2px;
}}
.enquiry__actions {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 18px;
}}
.enquiry__submit {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #7c5cfc, #4f8dfd 62%, #38bdf8) !important;
  color: #ffffff !important;
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  box-shadow: 0 8px 26px rgba(124, 92, 252, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
}}
.enquiry__submit:hover:not(:disabled) {{
  transform: translateY(-1px);
  box-shadow: 0 12px 32px rgba(56, 189, 248, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.35) !important;
}}
.enquiry__submit:disabled {{
  opacity: 0.72;
  cursor: wait;
}}
.enquiry__arr {{
  transition: transform 0.18s var(--ease);
}}
.enquiry__submit:hover .enquiry__arr {{
  transform: translateX(3px);
}}
.enquiry__mailto {{
  font-size: 0.84rem;
  color: var(--text-3);
  text-decoration: underline;
  text-underline-offset: 3px;
}}
.enquiry__mailto:hover {{
  color: var(--text);
}}
.enquiry__note {{
  margin: 0;
  font-size: 0.8rem;
  line-height: 1.5;
  color: var(--text-3);
}}
.enquiry__status {{
  padding: 13px 16px;
  border-radius: 12px;
  font-size: 0.88rem;
  line-height: 1.5;
}}
.enquiry__status--ok {{
  background: rgba(45, 212, 191, 0.12);
  border: 1px solid rgba(45, 212, 191, 0.38);
  color: #99f6e4;
}}
[data-theme="light"] .enquiry__status--ok {{
  background: rgba(13, 148, 136, 0.09);
  border-color: rgba(13, 148, 136, 0.32);
  color: #0f766e;
}}
.enquiry__status--err {{
  background: rgba(251, 113, 133, 0.12);
  border: 1px solid rgba(251, 113, 133, 0.36);
  color: #fecdd3;
}}
[data-theme="light"] .enquiry__status--err {{
  background: rgba(225, 29, 72, 0.08);
  border-color: rgba(225, 29, 72, 0.28);
  color: #be123c;
}}

/* Unified compact 3-column footer */
.footer {{
  padding-block: clamp(40px, 5vw, 58px) clamp(26px, 3vw, 36px);
}}
.footer__grid--unified {{
  display: grid;
  gap: 28px 40px;
}}
@media (min-width: 780px) {{
  .footer__grid--unified {{
    grid-template-columns: minmax(0, 1.5fr) minmax(0, 0.85fr) minmax(0, 1fr);
    align-items: start;
  }}
}}
.footer__hours {{
  font-size: 0.78rem;
  color: var(--text-3);
  margin-left: 3px;
}}
.footer__bottom {{
  margin-top: 32px;
  padding-top: 18px;
}}
.footer__loc {{
  margin-left: auto;
  color: var(--text-3);
}}
@media (max-width: 600px) {{
  .footer__loc {{
    margin-left: 0;
  }}
}}
"""
    p.write_text(txt.rstrip() + "\n" + addition, encoding="utf-8")
    print("Updated assets/theme-cosmic.css")


if __name__ == "__main__":
    patch_html_pages()
    patch_app_js()
    patch_i18n_js()
    patch_theme_css()
    print("ALL UX & FOOTER UPGRADES APPLIED.")
