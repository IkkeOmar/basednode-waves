#!/usr/bin/env python3
"""
Apply Omar's 9-point design, animation & copy polish pass:
1. Replace VVS-specific phrasing ("Trades / VVS", plumber) with general trades / håndværkere.
2. Update hero, contact panel & footer call/SMS note: reachable anytime, even outside business hours.
3. Upgrade Hero mouse-interactive wave (renderCoherent) for full-width X/Y responsiveness & smooth spring lerp.
4. Calm, Apple-inspired quantum tunneling animation (renderTunneling).
5. Upgrade Missed-call agent copy (tab, n=1 card, FAQ #1) to highlight context gathering & owner Yes/No approval.
6. Fill empty desktop right column next to "Build it from scratch" (g4 / n=10) with an open-source / case-by-case companion card.
7. Polish Cyber Security (#security & g5) with a richer, more distinct accent presence in Dark & Light modes.
8. Fix #faq background wave contrast & add frosted readable cards for all 11 FAQ items + keep FAQPage JSON-LD synced.
"""
import json
import re
import subprocess
from pathlib import Path

REPO = Path("/home/omar/2026-12-20/basednode-waves")
VER = "20261224a"

# ---------------------------------------------------------------------------
# 1. Patch assets/quantum-waves.js (responsive hero coherent + calm Apple tunneling)
# ---------------------------------------------------------------------------
def patch_quantum_waves():
    p = REPO / "assets/quantum-waves.js"
    s = p.read_text(encoding="utf-8")

    # Add smoothX, smoothY lerped pointer state
    old_state = "    let mouseX = 0.5, mouseY = 0.5;"
    new_state = "    let mouseX = 0.5, mouseY = 0.5;\n    let smoothX = 0.5, smoothY = 0.5;"
    if "let smoothX" not in s:
        assert old_state in s
        s = s.replace(old_state, new_state, 1)

    # Update initial tunneling packet to calmer Apple-like k=16, wider sigma=0.075
    s = s.replace(
        "const packets = [{ x: 0.1, age: 0, sigma: 0.05, k: 42 }];",
        "const packets = [{ x: 0.08, age: 0, sigma: 0.075, k: 16 }];",
    )

    # Upgrade renderCoherent() for full-width X & Y responsiveness + smooth spring easing
    old_coherent = re.search(r'    function renderCoherent\(\) \{[\s\S]*?ctx\.drawImage\(fieldCanvas, 0, 0, W, H\);\s*\}', s)
    assert old_coherent, "renderCoherent not found"
    new_coherent = """    function renderCoherent() {
      // Smooth Apple-like pointer easing across the entire hero width & height
      smoothX += (mouseX - smoothX) * 0.085;
      smoothY += (mouseY - smoothY) * 0.085;

      // Full X-axis range shifts both emitter focal point and phase across multiple fringes;
      // Y-axis gently opens or tightens the twin-source separation.
      const x1 = fieldW * (0.10 + smoothX * 0.34);
      const sep = fieldH * (0.09 + smoothY * 0.16 + 0.025 * Math.sin(time * 0.32));
      const y1 = fieldH * 0.5 - sep;
      const y2 = fieldH * 0.5 + sep;
      const phi = (smoothX - 0.5) * Math.PI * 5.5 + time * 0.20;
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
            const a = Math.min(0.55, intensity * 0.52);
            const rB = 104 + (2 - 104) * m, gB = 70 + (132 - 70) * m, bB = 240 + (199 - 240) * m;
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
    }"""
    s = s[:old_coherent.start()] + new_coherent + s[old_coherent.end():]

    # Upgrade renderTunneling() to calm, Apple-inspired serene ribbons
    old_tunn = re.search(r'    function renderTunneling\(dt\) \{[\s\S]*?\n    \}\n\n    function renderAharonovBohm', s)
    assert old_tunn, "renderTunneling not found"
    new_tunn = """    function renderTunneling(dt) {
      const light = isLight();
      ctx.fillStyle = light ? '#f5f6fb' : '#0b0d17';
      ctx.fillRect(0, 0, W, H);

      const bx1 = W * 0.49;
      const bWidth = Math.max(18, W * 0.048);
      const centerY = H * 0.52;

      // Subtle, whisper-quiet Apple-style frosted glass barrier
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

      // Gentle, unhurried packet cadence
      if (packets[packets.length - 1].age > 6.2 && packets.length < 2) {
        packets.push({ x: 0.04, age: 0, sigma: 0.075, k: 16 });
      }

      const barrierNorm = 0.49;
      const bwNorm = bWidth / W;
      const tAmp = Math.min(0.82, Math.max(0.24, Math.exp(-v0 * 1.25)));
      const rAmp = Math.sqrt(Math.max(0.08, 1 - tAmp * tAmp)) * 0.62;
      const samples = W < 640 ? 140 : 240;

      for (let i = packets.length - 1; i >= 0; i--) {
        const p = packets[i];
        p.age += dt * speed;
        p.x += dt * speed * 0.082;

        const sigmaPx = p.sigma * W * (1 + p.age * 0.045);
        const pts = [];
        for (let s = 0; s <= samples; s++) {
          const xn = s / samples;
          const x = xn * W;
          let amp = 0;
          if (xn < barrierNorm) {
            const dInc = (xn - p.x) * W;
            amp += Math.exp(-(dInc * dInc) / (2 * sigmaPx * sigmaPx)) * Math.cos(p.k * xn - time * 2.2);
            const dRefl = (xn - (2 * barrierNorm - p.x)) * W;
            amp -= rAmp * Math.exp(-(dRefl * dRefl) / (2 * sigmaPx * sigmaPx)) * Math.cos(-p.k * xn - time * 2.2);
          } else if (xn <= barrierNorm + bwNorm) {
            const local = (xn - barrierNorm) / bwNorm;
            const dEdge = (barrierNorm - p.x) * W;
            amp += Math.exp(-(dEdge * dEdge) / (2 * sigmaPx * sigmaPx)) * Math.exp(-local * 1.9 * v0) * Math.cos(p.k * barrierNorm - time * 2.2);
          } else {
            const dTrans = (xn - p.x) * W;
            amp += tAmp * Math.exp(-(dTrans * dTrans) / (2 * sigmaPx * sigmaPx)) * Math.cos(p.k * xn - time * 2.2);
          }
          const y = centerY - amp * (H * 0.21) * gain;
          pts.push([x, y]);
        }

        const wg = ctx.createLinearGradient(0, centerY, W, centerY);
        wg.addColorStop(0, light ? 'rgba(104, 70, 240, 0.0)' : 'rgba(124, 92, 252, 0.0)');
        wg.addColorStop(0.18, light ? 'rgba(104, 70, 240, 0.55)' : 'rgba(124, 92, 252, 0.72)');
        wg.addColorStop(0.50, light ? 'rgba(14, 165, 233, 0.65)' : 'rgba(56, 189, 248, 0.85)');
        wg.addColorStop(0.82, light ? 'rgba(13, 148, 136, 0.52)' : 'rgba(45, 212, 191, 0.68)');
        wg.addColorStop(1, light ? 'rgba(13, 148, 136, 0.0)' : 'rgba(45, 212, 191, 0.0)');

        // Soft luminous ambient halo stroke
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(pts[0][0], pts[0][1]);
        for (let j = 1; j < pts.length - 1; j++) {
          const xc = (pts[j][0] + pts[j + 1][0]) * 0.5;
          const yc = (pts[j][1] + pts[j + 1][1]) * 0.5;
          ctx.quadraticCurveTo(pts[j][0], pts[j][1], xc, yc);
        }
        ctx.strokeStyle = wg;
        ctx.lineWidth = 6;
        ctx.globalAlpha = light ? 0.14 : 0.20;
        ctx.stroke();

        // Crisp hairline primary ribbon
        ctx.lineWidth = 1.6;
        ctx.globalAlpha = light ? 0.75 : 0.88;
        ctx.stroke();
        ctx.restore();

        if (p.x > 1.32) {
          packets.splice(i, 1);
          if (packets.length === 0) packets.push({ x: 0.04, age: 0, sigma: 0.075, k: 16 });
        }
      }
    }

    function renderAharonovBohm"""
    s = s[:old_tunn.start()] + new_tunn + s[old_tunn.end():]
    p.write_text(s, encoding="utf-8")
    print("Updated assets/quantum-waves.js (full-width hero coherent + calm Apple tunneling)")


# ---------------------------------------------------------------------------
# 2. Copy upgrades (EN in HTML, DA in assets/i18n.js)
# ---------------------------------------------------------------------------
EN_UPDATES = {
    # 1. VVS -> general trades
    "fig_co1": "Trades",
    "who1_body": "Tradespeople, clinics, shops and studios.",

    # 2. Call/SMS anytime (even outside business hours)
    "hero_call_pre": "You can also call or text ",
    "hero_call_post": " anytime — even outside business hours (often easier to catch me then) — or just send an email.",
    "next_call_pre": "Prefer a quick call or text? Reach me on ",
    "next_call_post": " anytime — even outside business hours — or ",
    "foot_hours": "(call / SMS anytime)",

    # 3. Missed-call agent: context gathering + owner Yes/No approval
    "sys_cap1": "A missed call becomes a qualified brief — booked automatically or sent to you for a quick Yes/No.",
    "sys_v2": "“Sorry, nobody is at the phone right now. I am the AI assistant. Tell me what you need, your address, and when suits you — I can book a slot or send the full brief to the owner.”",
    "sys_k3": "Summary",
    "sys_v3": "Owner gets brief: job, area & Thursday 14:00 — “Book this customer? Yes / No”",
    "sys_v4": "One tap confirms (or auto-books), and the customer gets an SMS confirmation.",

    "v3_missed-call_out": "Answers missed calls, gathers the job context, and books or asks you Yes/No — zero lost leads.",
    "v3_missed-call_sum": "When you are on a job or with a client, missed calls go straight to the next number on Google. This agent picks up when you cannot, asks the exact questions you need (what is needed, where, urgency, preferred time), and either books directly into your calendar or forwards a clean summary to you: “Missed call from Anders — here are the details and requested time. Book him? Yes / No.”",
    "v3_missed-call_ex": "A Copenhagen tradesperson misses ~6 calls a week while on a job. Now the agent collects the job details, location, and preferred time in under a minute and sends a one-tap Yes/No approval (or books straight into the calendar). 2–3 extra jobs booked weekly without touching the phone.",
    "v3_missed-call_i1": "Gathers job details, location, urgency, and preferred time automatically",
    "v3_missed-call_i2": "Either books directly into your calendar OR texts you a full brief with one-tap Yes/No approval",
    "v3_missed-call_i3": "After-hours triage that captures every request and forwards urgent jobs immediately",

    # 4. FAQ #1 synced with context gathering + Yes/No owner approval
    "faq1_a1": "When a call comes in and nobody picks up, an AI voice agent answers. It states plainly that nobody is at the phone and that it is an AI. It then gathers the exact context needed for an informed booking decision — what needs to be done, where, how urgent it is, and when the caller is free — along with their name and contact details. Depending on how you want it set up, it either books directly into your calendar or sends you a short brief: “You missed this call, here are the details and requested slot — should I book them? Yes / No.” All data is handled under the GDPR with a written data-processing agreement.",
    "faq1_a2": "If the caller prefers to hang up, they automatically get an SMS with a link to describe the job or book a time themselves. You get the full context in one place, and no customer is lost just because you were busy.",
}

DA_UPDATES = {
    "fig_co1": "Håndværkere",
    "who1_body": "Håndværkere, klinikker, butikker og værksteder.",

    "hero_call_pre": "Du kan også bare ringe eller sende en SMS på ",
    "hero_call_post": " — også uden for normal arbejdstid (der er chancen faktisk endnu større for, at jeg tager den) — eller send bare en mail.",
    "next_call_pre": "Vil du hellere ringe eller skrive en SMS? Fang mig på ",
    "next_call_post": " — også uden for normal arbejdstid — eller ",
    "foot_hours": "(ring / SMS når som helst)",

    "sys_cap1": "Et ubesvaret opkald bliver til en samlet opsummering — booket automatisk eller sendt til dig med et hurtigt Ja/Nej.",
    "sys_v2": "“Beklager, der er ingen ved telefonen lige nu. Jeg er AI-assistenten. Fortæl mig kort hvad du skal have hjælp til, din adresse og hvornår det passer — så booker jeg eller sender det hele videre til ejeren.”",
    "sys_k3": "Beslutning",
    "sys_v3": "Ejeren får besked: opgave, område & torsdag kl. 14:00 — “Skal jeg booke kunden? Ja / Nej”",
    "sys_v4": "Ét tryk bekræfter (eller booker automatisk), og kunden får en SMS-bekræftelse.",

    "v3_missed-call_out": "Tager ubesvarede opkald, samler kontekst og booker — eller spørger dig Ja/Nej. Ingen tabte henvendelser.",
    "v3_missed-call_sum": "Når du er ude på en opgave eller sidder med en kunde, ryger ubesvarede opkald direkte videre til næste nummer på Google. Agenten tager telefonen, stiller præcis de spørgsmål du har brug for (opgave, område, hastende?, ønsket tidspunkt), og enten booker direkte i din kalender eller sender dig en skarp besked: “Du missede et opkald fra Anders — her er detaljerne og ønsket tid. Skal jeg booke ham? Ja / Nej.”",
    "v3_missed-call_ex": "En håndværker i København misser ca. 6 opkald om ugen midt i en opgave. Nu indsamler agenten opgave, adresse og ønsket tid på under et minut og sender enten en Ja/Nej-godkendelse til ejeren eller booker direkte. Det giver 2–3 ekstra bookinger om ugen.",
    "v3_missed-call_i1": "Indsamler automatisk opgave, adresse, hastende-niveau og ønsket tidspunkt",
    "v3_missed-call_i2": "Booker enten direkte i kalenderen ELLER sender dig fuld kontekst med ét-kliks Ja/Nej",
    "v3_missed-call_i3": "Aften- og weekend-triage der samler alt og kun viderestiller akutte opgaver",

    "faq1_a1": "Når telefonen ringer og ingen tager den, svarer en AI-stemmeagent. Den siger tydeligt, at ingen er ved telefonen, og at den er en AI. Derefter indsamler den præcis den information, der skal til for en god beslutning — hvad opgaven handler om, hvor det er, hvor meget det haster, og hvornår kunden kan — sammen med navn og kontaktoplysninger. Alt efter hvad du foretrækker, booker den enten direkte i din kalender eller sender dig en kort opsummering: “Du missede dette opkald, her er oplysningerne og ønsket tidspunkt — skal jeg booke kunden? Ja / Nej.” Alle data behandles efter GDPR med en skriftlig databehandleraftale.",
    "faq1_a2": "Hvis kunden foretrækker at lægge på, får de automatisk en SMS med et link, hvor de selv kan beskrive opgaven eller booke en tid. Du får hele konteksten samlet ét sted, og ingen kunde går tabt, bare fordi du havde hænderne fulde.",
}

G4_ASIDE_DA = {
    "g4_aside_eyebrow": "Sådan fungerer det",
    "g4_aside_title": "Bygget fra bunden — på skuldrene af open source.",
    "g4_aside_body": "Apps, hjemmesider og interne værktøjer bygges rent fra bunden til din hverdag, men altid oven på gennemprøvede open source-fundamenter, så du aldrig betaler for at opfinde den dybe tallerken igen. Det fungerer helt som en almindelig, gennemsigtig aftale med et softwarehus — omfang, milepæle og pris aftales fra sag til sag ud fra det, du faktisk har brug for.",
    "g4_aside_p1": "Aftalt fra sag til sag",
    "g4_aside_p2": "Gennemprøvet open source",
    "g4_aside_p3": "100 % dit ved aflevering",
    "g4_aside_cta": "Tal med mig om din idé",
}

G4_ASIDE_HTML = """          <aside class="scard scard--aside scard--g4" aria-label="How custom builds work">
            <div class="scard__body">
              <span class="aside__eyebrow" data-i18n="g4_aside_eyebrow">How it works</span>
              <h3 class="aside__title" data-i18n="g4_aside_title">Built from scratch — on the shoulders of open source.</h3>
              <p class="aside__body" data-i18n="g4_aside_body">Apps, websites, and internal tools are built cleanly from scratch for your exact workflow, standing on battle-tested open-source foundations so you never pay to reinvent wheels. It works like a straightforward agreement with a software house — scope, milestones, and price agreed case by case based on what you actually need.</p>
              <ul class="aside__pills">
                <li data-i18n="g4_aside_p1">Case-by-case scope</li>
                <li data-i18n="g4_aside_p2">Proven open source</li>
                <li data-i18n="g4_aside_p3">100% yours at handover</li>
              </ul>
            </div>
            <div class="scard__foot">
              <a class="scard__more" href="/contact">
                <span data-i18n="g4_aside_cta">Discuss your idea</span><span class="scard__arr" aria-hidden="true">→</span>
              </a>
            </div>
          </aside>"""


def replace_i18n_html_value(html: str, key: str, new_val: str):
    pat = re.compile(rf'(data-i18n="{re.escape(key)}"[^>]*>)([^<]*)(</)', re.MULTILINE)
    return pat.subn(lambda m: m.group(1) + new_val + m.group(3), html)


def patch_html_pages():
    for fname in ["index.html", "services.html", "about.html", "contact.html", "privacy.html"]:
        p = REPO / fname
        s = p.read_text(encoding="utf-8")

        for k, v in EN_UPDATES.items():
            s, _ = replace_i18n_html_value(s, k, v)

        # Add G4 Build-from-scratch companion aside in index.html & services.html
        if fname in ("index.html", "services.html") and "scard--aside" not in s:
            # Find the g4 svcgrid--1 block and upgrade it to svcgrid--2 + insert aside after </article>
            pat_g4 = re.compile(
                r'(<header class="catv3__head">\s*<h2 class="catv3__title" data-i18n="g4_title">[\s\S]*?</header>\s*)<div class="svcgrid svcgrid--1">([\s\S]*?</article>)(\s*</div>)',
                re.S,
            )
            s, n = pat_g4.subn(
                lambda m: m.group(1) + '<div class="svcgrid svcgrid--2 svcgrid--g4">' + m.group(2) + "\n" + G4_ASIDE_HTML + m.group(3),
                s,
                count=1,
            )
            assert n == 1, f"Failed to add g4 companion aside in {fname}"
            print(f"{fname}: added Build-from-scratch companion aside card")

        # Soften #faq background canvas opacity & speed on index.html
        if fname == "index.html":
            s = s.replace(
                '<canvas data-quantum-wave="harmonic" data-opacity="0.20" data-speed="0.32" data-scale="0.45" aria-hidden="true"></canvas>',
                '<canvas data-quantum-wave="harmonic" data-opacity="0.09" data-speed="0.20" data-scale="0.45" aria-hidden="true"></canvas>',
            )
            # Also sync faq1 in FAQPage JSON-LD so schema matches visible text!
            old_faq1_ld = 'When a call comes in and nobody picks up, an AI voice agent answers.'
            if old_faq1_ld in s:
                m_ld = re.search(r'<script type="application/ld\+json">([\s\S]*?)</script>', s)
                if m_ld:
                    ld = json.loads(m_ld.group(1))
                    for node in ld.get("@graph", []):
                        if node.get("@type") == "FAQPage":
                            for qa in node.get("mainEntity", []):
                                if "missed-call" in qa.get("name", "").lower():
                                    qa["acceptedAnswer"]["text"] = EN_UPDATES["faq1_a1"] + " " + EN_UPDATES["faq1_a2"]
                    new_ld = '<script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + "\n  </script>"
                    s = s[:m_ld.start()] + new_ld + s[m_ld.end():]
                    print("index.html: synced FAQPage JSON-LD with updated faq1 copy")

        # Cache-bust JS & CSS
        s = re.sub(r'assets/quantum-waves\.js(\?v=[0-9a-zA-Z]+)?', f'assets/quantum-waves.js?v={VER}', s)
        s = re.sub(r'assets/theme-cosmic\.css(\?v=[0-9a-zA-Z]+)?', f'assets/theme-cosmic.css?v={VER}', s)
        s = re.sub(r'assets/i18n\.js(\?v=[0-9a-zA-Z]+)?', f'assets/i18n.js?v={VER}', s)
        p.write_text(s, encoding="utf-8")
        print(f"Updated {fname}")


def patch_i18n():
    payload = json.dumps({"da": DA_UPDATES, "g4": G4_ASIDE_DA}, ensure_ascii=False)
    node_script = f"""
const fs = require('fs'), vm = require('vm');
const ctx = {{ window: {{}} }};
vm.runInNewContext(fs.readFileSync('assets/i18n.js', 'utf8'), ctx);
const d = ctx.window.BN_I18N;
const add = {payload};

for (const page of ['home', 'services', 'about', 'contact', 'privacy']) {{
  const dict = d[page].da;
  for (const [k, v] of Object.entries(add.da)) {{
    if (k in dict) dict[k] = v;
  }}
  dict.foot_hours = add.da.foot_hours;
}}
Object.assign(d.home.da, add.g4);
Object.assign(d.services.da, add.g4);

fs.writeFileSync('assets/i18n.js', '/* BasedNode Danish translations (EN is inline in HTML) */\\nwindow.BN_I18N = ' + JSON.stringify(d, null, 2) + ';\\n', 'utf8');
console.log('Updated assets/i18n.js cleanly.');
"""
    subprocess.run(["node", "-e", node_script], cwd=REPO, check=True)


def patch_css():
    p = REPO / "assets/theme-cosmic.css"
    s = p.read_text(encoding="utf-8")
    marker = "/* === POLISH ROUND 2: G4 ASIDE, SECURITY ACCENT & FAQ READABILITY === */"
    if marker in s:
        s = s[:s.index(marker)].rstrip() + "\n"

    addition = f"""
{marker}

/* 1. Build-from-scratch companion aside card (fills empty desktop right column cleanly) */
.scard--aside {{
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  border-style: dashed;
  border-color: rgba(56, 189, 248, 0.28);
  background:
    radial-gradient(420px 220px at 90% 10%, rgba(56, 189, 248, 0.09), transparent 70%),
    linear-gradient(180deg, rgba(16, 22, 38, 0.68), rgba(11, 15, 28, 0.78));
}}
[data-theme="light"] .scard--aside {{
  border-color: rgba(14, 165, 233, 0.34);
  background:
    radial-gradient(420px 220px at 90% 10%, rgba(14, 165, 233, 0.08), transparent 70%),
    linear-gradient(180deg, #ffffff, #f5f8fc);
}}
.aside__eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--mono);
  font-size: 0.70rem;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--ok);
  margin-bottom: 10px;
}}
.aside__eyebrow::before {{
  content: "";
  width: 14px;
  height: 1.5px;
  background: var(--ok);
  border-radius: 2px;
}}
.aside__title {{
  margin: 0 0 12px;
  font-size: clamp(1.12rem, 1.5vw, 1.28rem);
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--text);
}}
.aside__body {{
  margin: 0 0 18px;
  font-size: 0.92rem;
  line-height: 1.6;
  color: var(--text-2);
}}
.aside__pills {{
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}}
.aside__pills li {{
  font-family: var(--mono);
  font-size: 0.72rem;
  letter-spacing: 0.04em;
  color: var(--text);
  padding: 5px 10px;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.26);
  background: rgba(56, 189, 248, 0.08);
}}
[data-theme="light"] .aside__pills li {{
  border-color: rgba(2, 132, 199, 0.24);
  background: rgba(2, 132, 199, 0.07);
  color: #0c4a6e;
}}

/* 2. Security section (#security) & g5 card — elevated polish & distinct teal/emerald-prism accent */
.catv3--g5 .catv3__bar {{
  background: linear-gradient(180deg, #2dd4bf, #38bdf8, #7c5cfc) !important;
  box-shadow: 0 0 18px rgba(45, 212, 191, 0.45);
}}
.scard--g5 {{
  border-color: rgba(45, 212, 191, 0.34) !important;
  background:
    radial-gradient(460px 220px at 85% 0%, rgba(45, 212, 191, 0.11), transparent 68%),
    linear-gradient(180deg, rgba(14, 24, 34, 0.82), rgba(11, 15, 26, 0.90)) !important;
  box-shadow: 0 18px 46px rgba(3, 12, 20, 0.45), inset 0 1px 0 rgba(45, 212, 191, 0.22);
}}
[data-theme="light"] .scard--g5 {{
  border-color: rgba(13, 148, 136, 0.32) !important;
  background:
    radial-gradient(460px 220px at 85% 0%, rgba(13, 148, 136, 0.09), transparent 68%),
    linear-gradient(180deg, #ffffff, #f3faf9) !important;
  box-shadow: 0 14px 34px rgba(13, 148, 136, 0.09);
}}

.sec {{
  background:
    radial-gradient(900px 420px at 15% 0%, rgba(45, 212, 191, 0.11), transparent 65%),
    radial-gradient(760px 380px at 88% 8%, rgba(56, 189, 248, 0.10), transparent 65%),
    var(--bg-2) !important;
}}
[data-theme="light"] .sec {{
  background:
    radial-gradient(900px 420px at 15% 0%, rgba(13, 148, 136, 0.08), transparent 65%),
    radial-gradient(760px 380px at 88% 8%, rgba(2, 132, 199, 0.07), transparent 65%),
    #f2f7f7 !important;
}}
.sec__prism {{
  height: 4px !important;
}}
.sec__prism::after {{
  height: 128px !important;
  opacity: 0.22 !important;
}}
.sec__eyebrow {{
  color: #2dd4bf !important;
}}
[data-theme="light"] .sec__eyebrow {{
  color: #0f766e !important;
}}
.sec__fig {{
  padding: clamp(22px, 3vw, 32px) !important;
  border-radius: 18px;
  border: 1px solid rgba(45, 212, 191, 0.24) !important;
  background: rgba(10, 17, 28, 0.68);
  box-shadow: 0 20px 50px rgba(2, 10, 18, 0.36), inset 0 1px 0 rgba(45, 212, 191, 0.18);
}}
[data-theme="light"] .sec__fig {{
  border-color: rgba(13, 148, 136, 0.24) !important;
  background: rgba(255, 255, 255, 0.86);
  box-shadow: 0 14px 36px rgba(13, 148, 136, 0.08);
}}
.sec__point {{
  border-top: 2px solid rgba(45, 212, 191, 0.34) !important;
}}
[data-theme="light"] .sec__point {{
  border-top-color: rgba(13, 148, 136, 0.34) !important;
}}
.sec__label {{
  color: #2dd4bf !important;
}}
[data-theme="light"] .sec__label {{
  color: #0f766e !important;
}}

/* 3. § 10 FAQ (#faq) — crisp readable frosted cards & calm veiled wave background */
#faq canvas[data-quantum-wave] {{
  -webkit-mask-image: radial-gradient(ellipse 85% 65% at 50% 25%, rgba(0,0,0,0.85), rgba(0,0,0,0.18) 72%, transparent 100%);
  mask-image: radial-gradient(ellipse 85% 65% at 50% 25%, rgba(0,0,0,0.85), rgba(0,0,0,0.18) 72%, transparent 100%);
}}
#faq .faq {{
  display: grid;
  gap: 10px;
}}
#faq .faq__item {{
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 14px;
  padding: 2px 20px;
  background: rgba(11, 14, 26, 0.84);
  -webkit-backdrop-filter: blur(10px);
  backdrop-filter: blur(10px);
  transition: border-color 0.2s var(--ease), background 0.2s var(--ease);
}}
#faq .faq__item:hover,
#faq .faq__item[open] {{
  border-color: rgba(124, 92, 252, 0.38);
  background: rgba(14, 19, 34, 0.92);
}}
[data-theme="light"] #faq .faq__item {{
  border-color: rgba(15, 23, 42, 0.12);
  background: rgba(255, 255, 255, 0.90);
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
}}
[data-theme="light"] #faq .faq__item:hover,
[data-theme="light"] #faq .faq__item[open] {{
  border-color: rgba(109, 75, 245, 0.34);
  background: #ffffff;
}}
#faq .faq__q {{
  color: var(--text);
  font-weight: 500;
}}
#faq .faq__a {{
  color: var(--text-2);
}}
@media (max-width: 520px) {{
  #faq .faq__item {{
    padding: 2px 15px;
  }}
}}
"""
    p.write_text(s.rstrip() + "\n" + addition, encoding="utf-8")
    print("Updated assets/theme-cosmic.css")


if __name__ == "__main__":
    patch_quantum_waves()
    patch_html_pages()
    patch_i18n()
    patch_css()
    print("ALL 9 POLISH ITEMS APPLIED CLEANLY.")
