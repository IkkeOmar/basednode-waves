#!/usr/bin/env python3
"""
Apply copy upgrades (Already using AI + Cybersecurity), technical SEO
(favicons, webmanifest, llms.txt, twitter:image, og:image:alt, enriched JSON-LD,
FAQPage schema), and bug fixes (light-mode flicker, privacy.html OG bug, 404.html).
"""
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

REPO = Path("/home/omar/2026-12-20/basednode-waves")
CACHE_VER = "20261222j"

# ---------------------------------------------------------------------------
# 1. Generate PNG & ICO favicons from assets/favicon.svg using headless Chromium + PIL
# ---------------------------------------------------------------------------
def generate_favicons():
    svg_path = REPO / "assets/favicon.svg"
    svg_text = svg_path.read_text(encoding="utf-8")

    # Ensure crisp dark circular/rounded badge look at high resolution (512x512)
    html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 512px; height: 512px; background: #0b0d17; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
svg {{ width: 448px; height: 448px; display: block; }}
</style></head>
<body>{svg_text}</body>
</html>"""

    html_transparent = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 512px; height: 512px; background: transparent; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
svg {{ width: 512px; height: 512px; display: block; }}
</style></head>
<body>{svg_text}</body>
</html>"""

    with tempfile.TemporaryDirectory(dir=REPO) as tmp:
        tmp = Path(tmp)
        f_bg = tmp / "bg.html"
        f_tr = tmp / "tr.html"
        p_bg = tmp / "bg512.png"
        p_tr = tmp / "tr512.png"
        f_bg.write_text(html, encoding="utf-8")
        f_tr.write_text(html_transparent, encoding="utf-8")

        for src, dst, extra in [
            (f_bg, p_bg, []),
            (f_tr, p_tr, ["--default-background-color=00000000"]),
        ]:
            cmd = [
                "/snap/bin/chromium",
                "--headless",
                "--no-sandbox",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=512,512",
                f"--screenshot={dst}",
                *extra,
                f"file://{src}",
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        im_bg = Image.open(p_bg).convert("RGBA")
        im_tr = Image.open(p_tr).convert("RGBA")

        # Save PWA / Apple icons on cosmic dark background (no harsh white edges on iOS/Android)
        im_bg.resize((512, 512), Image.LANCZOS).save(REPO / "assets/icon-512.png", "PNG", optimize=True)
        im_bg.resize((192, 192), Image.LANCZOS).save(REPO / "assets/icon-192.png", "PNG", optimize=True)
        im_bg.resize((180, 180), Image.LANCZOS).save(REPO / "assets/apple-touch-icon.png", "PNG", optimize=True)
        # Copy apple-touch-icon to root too (Safari requests /apple-touch-icon.png by default)
        im_bg.resize((180, 180), Image.LANCZOS).save(REPO / "apple-touch-icon.png", "PNG", optimize=True)

        # Save 48x48 PNG for Google Search SERP favicon requirement (multiple of 48px)
        im_tr.resize((48, 48), Image.LANCZOS).save(REPO / "assets/favicon-48x48.png", "PNG", optimize=True)

        # Save multi-size favicon.ico at site root (16, 32, 48)
        im_tr.save(
            REPO / "favicon.ico",
            format="ICO",
            sizes=[(16, 16), (32, 32), (48, 48)],
        )
    print("Generated favicon.ico, apple-touch-icon.png, favicon-48x48.png, icon-192.png, icon-512.png")


# ---------------------------------------------------------------------------
# 2. Write site.webmanifest & llms.txt & update sitemap.xml
# ---------------------------------------------------------------------------
def write_static_seo_files():
    manifest = {
        "name": "BasedNode",
        "short_name": "BasedNode",
        "description": "AI, workflow automation, missed-call agents, and defensive AI security audits for small businesses in Copenhagen.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0b0d17",
        "theme_color": "#0b0d17",
        "icons": [
            {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    (REPO / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    llms_txt = """# BasedNode

> AI systems, workflow automation, missed-call agents, and defensive offensive-AI security audits for small and mid-size businesses in Copenhagen, Denmark.

BasedNode (legal name: Based Node, Danish CVR: 43750194) is run by Omar Jennane, an AI engineer with a background in physics and nanotechnology from DTU (Technical University of Denmark). Every system is built directly by the engineer you talk to, delivered with clean documentation, and owned by the client.

## Key Pages

- [Home](https://www.basednode.xyz/): Overview of systems, how BasedNode works, pricing models, defensive AI security audits, and FAQ.
- [What I Build (11 Systems)](https://www.basednode.xyz/services): Full catalog of 11 concrete systems with examples, deliverables, and transparent pricing.
- [About Omar Jennane](https://www.basednode.xyz/about): Background, engineering approach, and why BasedNode is intentionally a one-person practice.
- [Contact](https://www.basednode.xyz/contact): Direct email (`omar@basednode.xyz`), Telegram, LinkedIn, and a short brief template.
- [Book a 30-Minute Call](https://book.basednode.xyz/): Free 30-minute introductory call ("Indledende samtale"), Monday–Friday 09:00–17:00 Europe/Copenhagen.
- [Privacy](https://www.basednode.xyz/privacy): Zero tracking cookies, zero third-party analytics, GDPR handling, and EU AI Act transparency.

## Core Services & Pricing (excl. VAT)

1. **Missed-call AI agent** (Fixed project price or revenue share): Answers missed calls 24/7 in Danish or English, discloses it is an AI (EU AI Act Art. 50), books jobs or sends an SMS booking link.
2. **Local visibility** (Fixed project price): Local SEO, Google Business Profile, ads, and repeatable content workflows without the owner needing to be on camera.
3. **Product & software builds** (Fixed project price or technical co-founder): MVPs, internal tools, and customer portals built directly without agency layers.
4. **Booking, reminders & follow-up** (From 4,000 DKK): Automated calendar booking, confirmations, reminders, and review follow-ups.
5. **Invoice & bookkeeping workflows** (From 4,000 DKK): Automated extraction, arithmetic checks, and posting from inbox to accounting.
6. **Custom internal AI agent** (From 6,000 DKK): One agent connected to existing mail, calendar, CRM, files, or webshop — model-agnostic so setups improve automatically as newer, cheaper models arrive.
7. **AI cost & model audit** (From 4,000 DKK): Cutting inflated LLM bills by routing tasks to the right models and removing unused SaaS overlap.
8. **Offensive AI security test (used defensively)** (1,500–2,000 DKK): Autonomous offensive penetration agents run defensively on local open-source models (nothing leaves Omar's hardware). Not just a PDF report — ~99% of small-business holes are permanently patched and re-tested; complex findings for larger companies are documented cleanly for specialist security firms.

## Contact & Identity

- Website: https://www.basednode.xyz/
- Booking: https://book.basednode.xyz/
- Email: omar@basednode.xyz
- Location: Copenhagen, Denmark (serving Copenhagen & Denmark, Danish and English)
- CVR: 43750194
- GitHub: https://github.com/IkkeOmar
- LinkedIn: https://www.linkedin.com/in/omar-jennane-576a26265
- Telegram: https://t.me/IkkeOmar
"""
    (REPO / "llms.txt").write_text(llms_txt, encoding="utf-8")

    # Verify sitemap.xml has all 5 pages with lastmod 2026-12-22
    sitemap = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://www.basednode.xyz/</loc>
    <lastmod>2026-12-22</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://www.basednode.xyz/services</loc>
    <lastmod>2026-12-22</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>https://www.basednode.xyz/about</loc>
    <lastmod>2026-12-22</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://www.basednode.xyz/contact</loc>
    <lastmod>2026-12-22</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://www.basednode.xyz/privacy</loc>
    <lastmod>2026-12-22</lastmod>
    <changefreq>yearly</changefreq>
    <priority>0.4</priority>
  </url>
</urlset>
"""
    (REPO / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print("Wrote site.webmanifest, llms.txt, updated sitemap.xml")


# ---------------------------------------------------------------------------
# 3. Copy upgrades (EN in HTML, DA in assets/i18n.js)
# ---------------------------------------------------------------------------
EN_UPDATES = {
    # Already using AI / What limits you + Integrate
    "tpl3_limit": "AI that is not connected to your work — and tools that stay frozen while models move on.",
    "tpl3_l2": "A setup that gets better over time: as stronger, cheaper models arrive, your system upgrades with them — and I cut what you overpay today.",
    "tpl3_l3": "Clean documentation and model-agnostic code, so you own it and never get locked in.",
    "int_answer": "That is what I build. An agent connected to the tools you already run, set up for your work, and built to get better over time as stronger, cheaper models arrive. No rebuild, and nothing new to learn.",

    # n = 11 SVG labels
    "f11_s1": "Pen-test",
    "f11_s2": "Patched",

    # n = 11 Security card (index.html + services.html)
    "v3_security_aft": "After: permanently patched & re-tested",
    "v3_security_out": "Offensive AI pen-testing used defensively — I find the holes and patch 99% of them permanently, not just hand over a PDF.",
    "v3_security_sum": "AI has democratized offensive penetration testing. Bad actors already use autonomous agents to probe small businesses; previously defending against that meant paying 40,000+ DKK for white-hat hackers. I run offensive penetration agents defensively on my own local open-source models to audit your site, booking, mail, and tools for 1,500–2,000 DKK — and it is not just a report. In 99% of small-business cases, the real holes are straightforward exploits or misconfigurations that I patch permanently and re-test. If a larger company has something genuinely complex, I document exact reproduction, severity, and scope so you can hand it straight to specialist security engineers without being overcharged.",
    "v3_security_ex": "A small firm had an exposed staging database, missing SPF/DMARC mail protection, and an open admin login. Offensive agents mapped all three in one afternoon; every hole was permanently patched and verified closed the same week.",
    "v3_security_i1": "Offensive AI pen-test on local open-source models (site, DNS/mail, APIs, exposed panels)",
    "v3_security_i2": "Permanent fixes included for the 99% of common misconfigs & quick exploits, then re-tested",
    "v3_security_i3": "Clean technical handoff dossier if a larger system ever needs specialist security engineers",
    "v3_security_f1": "Your stack",
    "v3_security_f2": "Pen-test agents",
    "v3_security_f3": "Exploits found",
    "v3_security_f4": "Permanent fix",
    "v3_security_f5": "Re-test & brief",
    "v3_security_own": "Closed holes, re-test verification, and a full written report of every finding, fix, and scope.",

    # Dedicated #security section on index.html
    "sec_title": "Offensive AI pen-testing, used defensively — and I actually close the holes.",
    "sec_desc": "AI has democratized offensive penetration testing — bad actors already run automated agents against small businesses every day. Before, testing your own defences meant hiring white-hat hackers for 40,000+ DKK. I run offensive penetration agents defensively on my own local open-source models to audit your entire exposed stack for 1,500–2,000 DKK excl. VAT. And it is not just a report: in 99% of cases, the real holes are straightforward misconfigurations or exploits that I patch permanently and re-test. If your company is larger and we uncover something deeply complex, I document it properly — exact steps, severity, and scope — so you can hand it straight to security specialists without being overcharged.",
    "sec_s2": "Pen-test agents",
    "sec_s2_sub": "offensive AI checks run defensively",
    "sec_s3_sub": "real exploits & open holes, ranked",
    "sec_s4": "Permanent fixes",
    "sec_s4_sub": "99% of issues patched directly",
    "sec_s5": "Re-test & handoff",
    "sec_s5_sub": "verified closed, or documented for specialists",
    "sec_refer_label": "When a larger system needs specialists",
    "sec_refer": "For 99% of small-business findings, I apply a permanent fix and verify it closed. If a larger company has a deep architectural flaw outside that scope, I do not bluff: I write a clean technical handoff so specialist security engineers can fix it fast without overcharging you.",
    "sec_w1_label": "White-hat rigor at small-business cost",
    "sec_w1": "Offensive AI agents probe every exposed surface with the same methods bad actors use — no 40,000 DKK consultancy retainer, and nothing skipped because someone was busy.",
    "sec_w2_label": "Local open-source models only",
    "sec_w2": "Every model that audits your systems is open source and runs on my own machines. Your vulnerabilities and system details never touch a third-party cloud AI.",
    "sec_w3_label": "Permanent fixes, not just a PDF",
    "sec_w3": "A report alone leaves the door open. I permanently patch the 99% of trivial and common holes, re-test to prove they are sealed, and give you full documentation of every finding and what was tested.",
}

DA_UPDATES = {
    "tpl3_limit": "AI, der ikke er forbundet til dit arbejde — og værktøjer, der står stille, mens modellerne udvikler sig.",
    "tpl3_l2": "En opsætning, der bliver bedre over tid: når stærkere og billigere modeller udkommer, følger dit system med — og jeg skærer i det, du betaler for meget for i dag.",
    "tpl3_l3": "Klar dokumentation og model-uafhængig kode, så du ejer det hele og aldrig er låst fast.",
    "int_answer": "Det er det, jeg bygger. En agent, der er forbundet til de værktøjer, du allerede kører, sat op til dit arbejde, og bygget til at blive bedre over tid, efterhånden som stærkere og billigere modeller udkommer. Ingen ombygning, og intet nyt at lære.",

    "f11_s1": "Pen-test",
    "f11_s2": "Lukket",

    "v3_security_aft": "Efter: lukket permanent & gentestet",
    "v3_security_out": "Offensiv AI-penetrationstest brugt defensivt — jeg finder hullerne og lukker 99 % permanent, ikke bare en PDF-rapport.",
    "v3_security_sum": "AI har demokratiseret offensiv penetrationstest. Angribere bruger allerede autonome agenter til at scanne mindre virksomheder; førhen krævede forsvaret white-hat-hackere til 40.000+ kr. Jeg kører offensive penetrationsagenter defensivt på mine egne lokale open source-modeller for at gennemgå hjemmeside, booking, mail og værktøjer for 1.500–2.000 kr. — og det er ikke bare en rapport. I 99 % af tilfældene for mindre virksomheder er hullerne konkrete fejlkonfigurationer eller sårbarheder, som jeg lukker permanent og gentester. Hvis en større virksomhed har et reelt komplekst fund, dokumenterer jeg præcis reproduktion, alvorsgrad og omfang, så I kan give det direkte videre til specialister uden at betale overpris.",
    "v3_security_ex": "En mindre virksomhed havde en eksponeret test-database, manglende SPF/DMARC på mail og et åbent admin-login. Offensive agenter kortlagde alle tre på én eftermiddag; hvert hul blev lukket permanent og verificeret lukket samme uge.",
    "v3_security_i1": "Offensiv AI-penetrationstest på lokale open source-modeller (hjemmeside, DNS/mail, API'er, eksponerede paneler)",
    "v3_security_i2": "Permanente rettelser inkluderet for de 99 % typiske fejlkonfigurationer og sårbarheder, derefter gentestet",
    "v3_security_i3": "Skarp teknisk overlevering, hvis et større system nogensinde kræver et specialiseret sikkerhedsfirma",
    "v3_security_f1": "Dine systemer",
    "v3_security_f2": "Pen-test-agenter",
    "v3_security_f3": "Fundne huller",
    "v3_security_f4": "Permanent fix",
    "v3_security_f5": "Gentest & rapport",
    "v3_security_own": "Lukkede huller, verificeret gentest og en samlet skriftlig rapport over alle fund, rettelser og omfang.",

    "sec_title": "Offensiv AI-penetrationstest brugt defensivt — og jeg lukker faktisk hullerne.",
    "sec_desc": "AI har demokratiseret offensiv penetrationstest — angribere kører allerede automatiserede agenter mod mindre virksomheder hver dag. Førhen krævede det white-hat-hackere til 40.000+ kr. at teste sit eget forsvar. Jeg kører offensive penetrationsagenter defensivt på mine egne lokale open source-modeller og gennemgår hele din eksponerede flade for 1.500–2.000 DKK ekskl. moms. Og det er ikke bare en rapport: i 99 % af tilfældene er de reelle huller ligetil fejlkonfigurationer eller sårbarheder, som jeg lukker permanent og gentester. Hvis din virksomhed er større, og vi finder noget dybt komplekst, dokumenterer jeg det ordentligt — præcise trin, alvorsgrad og omfang — så du kan give det direkte videre til sikkerhedsspecialister uden at betale overpris.",
    "sec_s2": "Pen-test-agenter",
    "sec_s2_sub": "offensive AI-tjek kørt defensivt",
    "sec_s3_sub": "reelle huller og sårbarheder, prioriteret",
    "sec_s4": "Permanente rettelser",
    "sec_s4_sub": "99 % af fund lukkes direkte",
    "sec_s5": "Gentest & rapport",
    "sec_s5_sub": "verificeret lukket, eller dokumenteret til specialister",
    "sec_refer_label": "Når et større system kræver specialister",
    "sec_refer": "I 99 % af tilfældene hos mindre virksomheder lukker jeg hullet permanent og gentester. Hvis en større virksomhed har en dyb arkitekturfejl uden for det omfang, bluffer jeg ikke: jeg skriver en skarp teknisk overlevering, så specialister kan lukke det hurtigt uden overpris.",
    "sec_w1_label": "White-hat-niveau til SMV-pris",
    "sec_w1": "Offensive AI-agenter gennemgår hver eksponeret flade med de samme metoder, som angribere bruger — uden en regning på 40.000 kr., og intet springes over, fordi nogen har travlt.",
    "sec_w2_label": "Kun lokale open source-modeller",
    "sec_w2": "Alle modeller, der gennemgår dine systemer, er open source og kører på mine egne maskiner. Dine sårbarheder og systemdata rammer aldrig en tredjeparts cloud-AI.",
    "sec_w3_label": "Permanente rettelser, ikke bare en PDF",
    "sec_w3": "En rapport alene efterlader døren åben. Jeg lukker permanent de 99 % typiske huller, gentester for at bevise at de er tætte, og giver dig fuld dokumentation for hvert fund og hvad der er testet.",
}


def replace_i18n_html_value(html: str, key: str, new_val: str) -> str:
    # Replace inner text of any element with data-i18n="key">...<
    pattern = re.compile(rf'(data-i18n="{re.escape(key)}"[^>]*>)([^<]*)(</)', re.MULTILINE)
    new_html, count = pattern.subn(lambda m: m.group(1) + new_val + m.group(3), html)
    return new_html, count


def build_jsonld(page_name: str, canonical_url: str, faq_pairs=None) -> str:
    org = {
        "@type": "ProfessionalService",
        "@id": "https://www.basednode.xyz/#organization",
        "name": "BasedNode",
        "legalName": "Based Node",
        "description": "AI systems, workflow automation, missed-call agents, and defensive offensive-AI security audits for small and mid-size businesses in Copenhagen.",
        "url": "https://www.basednode.xyz/",
        "logo": "https://www.basednode.xyz/assets/icon-512.png",
        "image": "https://www.basednode.xyz/assets/og-20261222.png",
        "email": "omar@basednode.xyz",
        "identifier": "CVR 43750194",
        "priceRange": "1,500–25,000+ DKK",
        "knowsLanguage": ["da", "en"],
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Copenhagen",
            "addressCountry": "DK",
        },
        "areaServed": [
            {"@type": "City", "name": "Copenhagen"},
            {"@type": "Country", "name": "Denmark"},
        ],
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "opens": "09:00",
                "closes": "17:00",
            }
        ],
        "founder": {
            "@type": "Person",
            "name": "Omar Jennane",
            "jobTitle": "AI engineer",
            "alumniOf": {"@type": "CollegeOrUniversity", "name": "Technical University of Denmark (DTU)"},
            "sameAs": [
                "https://www.linkedin.com/in/omar-jennane-576a26265",
                "https://github.com/IkkeOmar",
                "https://t.me/IkkeOmar",
            ],
        },
        "sameAs": [
            "https://www.linkedin.com/in/omar-jennane-576a26265",
            "https://github.com/IkkeOmar",
            "https://t.me/IkkeOmar",
        ],
        "potentialAction": {
            "@type": "ReserveAction",
            "name": "Book a 30-minute introductory call",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": "https://book.basednode.xyz/",
                "actionPlatform": [
                    "http://schema.org/DesktopWebPlatform",
                    "http://schema.org/MobileWebPlatform",
                ],
            },
        },
    }

    if page_name in ("index.html", "services.html"):
        org["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": "BasedNode AI & Automation Systems",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Missed-call AI voice & SMS agent"}},
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Local visibility & ad automation"}},
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Booking, reminders & invoicing automation"}},
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Custom internal AI agents & LLM cost reduction"}},
                {
                    "@type": "Offer",
                    "priceCurrency": "DKK",
                    "price": "1500",
                    "itemOffered": {"@type": "Service", "name": "Defensive offensive-AI security test & permanent patching"},
                },
            ],
        }

    graph = [
        org,
        {
            "@type": "WebSite",
            "@id": "https://www.basednode.xyz/#website",
            "url": "https://www.basednode.xyz/",
            "name": "BasedNode",
            "inLanguage": ["en", "da-DK"],
            "publisher": {"@id": "https://www.basednode.xyz/#organization"},
        },
        {
            "@type": "WebPage",
            "@id": f"{canonical_url}#webpage",
            "url": canonical_url,
            "isPartOf": {"@id": "https://www.basednode.xyz/#website"},
            "about": {"@id": "https://www.basednode.xyz/#organization"},
        },
    ]

    if faq_pairs:
        graph.append({
            "@type": "FAQPage",
            "@id": "https://www.basednode.xyz/#faq",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in faq_pairs
            ],
        })

    payload = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">\n' + json.dumps(payload, indent=2, ensure_ascii=False) + "\n  </script>"


def extract_faqs(index_html: str):
    faqs = []
    for m in re.finditer(r'<details class="faq__item">([\s\S]*?)</details>', index_html):
        block = m.group(1)
        qm = re.search(r'<summary[^>]*><span[^>]*>(.*?)</span>', block, re.S)
        ps = re.findall(r'<p data-i18n="faq\d+_a\d+"[^>]*>(.*?)</p>', block, re.S)
        if qm and ps:
            q = re.sub(r'\s+', ' ', qm.group(1)).strip()
            a = " ".join(re.sub(r'\s+', ' ', p).strip() for p in ps)
            faqs.append((q, a))
    return faqs


def patch_head(html: str, page_name: str, canonical_url: str, faq_pairs=None) -> str:
    # 1. Fix privacy.html copy-pasted OG/Twitter tags
    if page_name == "privacy.html":
        html = html.replace(
            '<meta property="og:title" content="About me — BasedNode" />',
            '<meta property="og:title" content="Privacy — BasedNode" />',
        )
        html = html.replace(
            '<meta property="og:description" content="It is just me. That is the point. An engineer from DTU who writes the code himself." />',
            '<meta property="og:description" content="How BasedNode handles personal data: no tracking cookies, no third-party analytics, and clear GDPR rules." />',
        )
        html = html.replace(
            '<meta name="twitter:title" content="About me — BasedNode" />',
            '<meta name="twitter:title" content="Privacy — BasedNode" />',
        )
        html = html.replace(
            '<meta name="twitter:description" content="It is just me. That is the point. An engineer from DTU who writes the code himself." />',
            '<meta name="twitter:description" content="How BasedNode handles personal data: no tracking cookies, no third-party analytics, and clear GDPR rules." />',
        )

    # 2. Fix theme-color for dark & light modes
    html = re.sub(
        r'<meta name="theme-color" content="[^"]*" />',
        '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0b0d17" />\n  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#f1f0ed" />',
        html,
        count=1,
    )

    # 3. Add og:image:alt and twitter:image if missing
    if 'og:image:alt' not in html and 'og:image:height' in html:
        html = html.replace(
            '<meta property="og:image:height" content="630" />',
            '<meta property="og:image:height" content="630" />\n  <meta property="og:image:alt" content="BasedNode — More customers, lower costs, and less administration. AI and automation for small businesses in Copenhagen." />',
        )
    if 'twitter:image' not in html and 'twitter:card' in html:
        html = html.replace(
            '<meta name="twitter:card" content="summary_large_image" />',
            '<meta name="twitter:card" content="summary_large_image" />\n  <meta name="twitter:image" content="https://www.basednode.xyz/assets/og-20261222.png" />',
        )

    # 4. Upgrade favicon links + add apple-touch-icon + site.webmanifest
    favicon_block = (
        '<link rel="icon" href="/favicon.ico" sizes="any" />\n'
        '  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml" />\n'
        '  <link rel="icon" href="assets/favicon-48x48.png" type="image/png" sizes="48x48" />\n'
        '  <link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180" />\n'
        '  <link rel="manifest" href="/site.webmanifest" />'
    )
    if 'site.webmanifest' not in html:
        html = html.replace(
            '<link rel="icon" href="assets/favicon.svg" type="image/svg+xml" />',
            favicon_block,
        )

    # 5. Fix inline <head> theme flicker bug (honor stored light/dark preference!)
    html = html.replace(
        'stored = "dark"; // preview is dark-only; ignore the stored preference',
        'if (stored !== "light" && stored !== "dark") stored = "dark";',
    )

    # 6. Bump cache-busters for i18n.js & theme-cosmic.css
    html = re.sub(r'assets/i18n\.js\?v=[0-9a-zA-Z]+', f'assets/i18n.js?v={CACHE_VER}', html)
    html = re.sub(r'assets/theme-cosmic\.css\?v=[0-9a-zA-Z]+', f'assets/theme-cosmic.css?v={CACHE_VER}', html)

    # 7. Replace JSON-LD with enriched schema
    if page_name != "404.html":
        new_ld = build_jsonld(page_name, canonical_url, faq_pairs=faq_pairs)
        html, n = re.subn(
            r'<script type="application/ld\+json">[\s\S]*?</script>',
            lambda _: new_ld,
            html,
            count=1,
        )
        assert n == 1, f"Failed to replace JSON-LD in {page_name}"
    else:
        # Clean links + theme script on 404.html
        html = html.replace('href="index.html"', 'href="/"')
        html = html.replace('href="contact.html"', 'href="/contact"')
        if 'bn-theme' not in html:
            theme_script = """  <script>
    (function () {
      var d = document.documentElement;
      var stored = null;
      try { stored = localStorage.getItem("bn-theme"); } catch (e) {}
      if (stored !== "light" && stored !== "dark") stored = "dark";
      d.setAttribute("data-theme", stored);
    })();
  </script>
</head>"""
            html = html.replace("</head>", theme_script, 1)

    return html


def patch_html_files():
    pages = [
        ("index.html", "https://www.basednode.xyz/"),
        ("services.html", "https://www.basednode.xyz/services"),
        ("about.html", "https://www.basednode.xyz/about"),
        ("contact.html", "https://www.basednode.xyz/contact"),
        ("privacy.html", "https://www.basednode.xyz/privacy"),
        ("404.html", "https://www.basednode.xyz/404"),
    ]

    for fname, url in pages:
        p = REPO / fname
        txt = p.read_text(encoding="utf-8")

        if fname in ("index.html", "services.html"):
            replaced = {}
            for k, v in EN_UPDATES.items():
                txt, cnt = replace_i18n_html_value(txt, k, v)
                if cnt:
                    replaced[k] = cnt
            print(f"{fname}: updated {len(replaced)} EN copy keys ({sum(replaced.values())} occurrences)")

        faqs = extract_faqs(txt) if fname == "index.html" else None
        if faqs is not None:
            print(f"index.html: extracted {len(faqs)} FAQ pairs for FAQPage JSON-LD")

        txt = patch_head(txt, fname, url, faq_pairs=faqs)
        p.write_text(txt, encoding="utf-8")


def patch_i18n_js():
    p = REPO / "assets/i18n.js"
    txt = p.read_text(encoding="utf-8")

    total_repl = 0
    for k, v in DA_UPDATES.items():
        # Match "key": "..." on its own line; use json.dumps for safe JS string escaping
        val_js = json.dumps(v, ensure_ascii=False)
        pat = re.compile(rf'("{re.escape(k)}"\s*:\s*)"(?:\\.|[^"\\])*"')
        txt, cnt = pat.subn(lambda m: m.group(1) + val_js, txt)
        if cnt == 0:
            raise RuntimeError(f"Expected key {k} not found in assets/i18n.js!")
        total_repl += cnt

    p.write_text(txt, encoding="utf-8")
    print(f"assets/i18n.js: updated {len(DA_UPDATES)} DA keys ({total_repl} total replacements across home + services)")


if __name__ == "__main__":
    generate_favicons()
    write_static_seo_files()
    patch_html_files()
    patch_i18n_js()
    print("ALL PATCHES APPLIED CLEANLY.")
