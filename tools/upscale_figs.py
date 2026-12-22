#!/usr/bin/env python3
"""Upscaled cosmic glass SVG diagrams for BasedNode:
  - 4 "What I build" tab flow figures (sysfig, 300x192) on index.html
  - 11 service figures (sfig, 320x128) on index.html and services.html

Preserves every data-i18n key verbatim, uses strictly monotonic SMIL keyTimes,
unique <defs> IDs per figure, and the BasedNode cosmic palette (--accent #7c5cfc,
--ok #38bdf8, --c-g4 #2dd4bf, --text #e9ecf5).
"""
import math
import os
import re

ROOT = "/home/omar/2026-12-20/basednode-waves"

P = "var(--accent)"        # #7c5cfc violet
PT = "var(--accent-text)"  # #a890ff light violet
C = "var(--ok)"            # #38bdf8 cyan
G = "var(--c-g4)"          # #2dd4bf teal/emerald
W = "#fb7185"              # coral (problem/before accent, used sparingly)
T = "var(--text)"
T2 = "var(--text-2)"
T3 = "var(--text-3)"
L1 = "var(--line)"
L2 = "var(--line-2)"


def hex_pts(cx, cy, r):
    return " ".join(
        f"{cx + r * math.cos(math.radians(60 * i - 90)):.1f},{cy + r * math.sin(math.radians(60 * i - 90)):.1f}"
        for i in range(6)
    )


def star_pts(cx, cy, r, ri=None):
    ri = r * 0.44 if ri is None else ri
    return " ".join(
        f"{cx + (r if i % 2 == 0 else ri) * math.cos(math.radians(36 * i - 90)):.1f},"
        f"{cy + (r if i % 2 == 0 else ri) * math.sin(math.radians(36 * i - 90)):.1f}"
        for i in range(10)
    )


def cap(x, y, s, key=None, size=10.0, fill=T2, anchor="middle", cls=None, weight=None):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    k = f' data-i18n="{key}"' if key else ""
    c = f' class="{cls}"' if cls else ""
    fw = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{a}{c}{fw}{k}>{s}</text>'


def glow_packet(path_d, dur=5.0, begin=0.0, fill="#38bdf8", r=2.6, key_times="0;0.08;0.88;0.96;1"):
    """Animated luminous signal packet with soft halo + bright core."""
    return (
        f'<g>'
        f'<circle r="{r * 2.1:.1f}" fill="{fill}" fill-opacity="0.28" opacity="0">'
        f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path_d}"/>'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="{key_times}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle r="{r:.1f}" fill="{fill}" opacity="0">'
        f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path_d}"/>'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="{key_times}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'</g>'
    )


def common_defs(pid):
    return (
        f'<defs>'
        f'<linearGradient id="{pid}g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#7c5cfc"/><stop offset="1" stop-color="#38bdf8"/>'
        f'</linearGradient>'
        f'<linearGradient id="{pid}gt" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="#2dd4bf"/>'
        f'</linearGradient>'
        f'<linearGradient id="{pid}card" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="var(--svg-card-top)" stop-opacity="0.94"/>'
        f'<stop offset="1" stop-color="var(--svg-card-bot)" stop-opacity="0.94"/>'
        f'</linearGradient>'
        f'<radialGradient id="{pid}halo" cx="0.5" cy="0.5" r="0.5">'
        f'<stop offset="0" stop-color="#7c5cfc" stop-opacity="0.34"/>'
        f'<stop offset="0.6" stop-color="#38bdf8" stop-opacity="0.10"/>'
        f'<stop offset="1" stop-color="var(--bg)" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{pid}chalo" cx="0.5" cy="0.5" r="0.5">'
        f'<stop offset="0" stop-color="#38bdf8" stop-opacity="0.28"/>'
        f'<stop offset="1" stop-color="var(--bg)" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )


def glass_card(x, y, w, h, pid, rx=10, stroke="var(--svg-stroke)", sw=1.1):
    """Dark cosmic glass card with subtle top specular rim (skipped on capsules)."""
    rim = "" if rx >= h / 2 else f'<line x1="{x + rx}" y1="{y + 0.7}" x2="{x + w - rx}" y2="{y + 0.7}" stroke="var(--svg-rim)" stroke-width="0.9" stroke-linecap="round"/>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{pid}card)" stroke="{stroke}" stroke-width="{sw}"/>' + rim


def ai_hex(cx, cy, r, pid, label="AI"):
    """Luminous BasedNode AI hexagon core with breathing orbital ring."""
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r * 1.9:.1f}" fill="url(#{pid}halo)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r + 5}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.28" stroke-width="1" stroke-dasharray="3 4"/>'
        f'<polygon points="{hex_pts(cx, cy, r)}" fill="url(#{pid}card)" stroke="url(#{pid}g)" stroke-width="1.6"/>'
        f'<polygon points="{hex_pts(cx, cy, r - 4)}" fill="rgba(124,92,252,0.16)" stroke="none"/>'
        + (f'<text x="{cx}" y="{cy + 3.6}" font-size="9.5" font-weight="600" text-anchor="middle" fill="{T}" class="m">{label}</text>' if label else
           f'<circle cx="{cx}" cy="{cy}" r="5" fill="url(#{pid}g)"/>')
    )


# =============================================================================
# PART 1: 4 "WHAT I BUILD" TAB FLOW DIAGRAMS (viewBox 0 0 300 192)
# =============================================================================

def sys_wrap(pid, label, body):
    return (
        f'<svg viewBox="0 0 300 192" role="img" aria-label="{label}" class="sysfig">'
        + common_defs(pid)
        + body
        + '</svg>'
    )


def sys_call():
    pid = "tb1_"
    o = []
    o.append(f'<circle cx="150" cy="96" r="68" fill="url(#{pid}halo)"/>')
    for gx in (30, 90, 150, 210, 270):
        for gy in (28, 96, 164):
            o.append(f'<circle cx="{gx}" cy="{gy}" r="0.9" fill="{T3}" fill-opacity="0.28"/>')

    p_in = "M86 96 C104 96, 108 96, 125 96"
    p_cal = "M175 88 C194 84, 198 58, 214 58"
    p_sms = "M175 104 C194 108, 198 138, 214 138"
    for d in (p_in, p_cal, p_sms):
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 4"/>')

    # Left card: Missed call card with pulsing ring waves
    o.append(glass_card(10, 52, 76, 88, pid, rx=12, stroke="rgba(251,113,133,0.38)"))
    o.append(f'<circle cx="48" cy="84" r="16" fill="rgba(251,113,133,0.12)" stroke="{W}" stroke-opacity="0.5" stroke-width="1.2"/>')
    o.append(f'<circle cx="48" cy="84" r="16" fill="none" stroke="{W}" stroke-width="1.1">'
             f'<animate attributeName="r" values="16;26" dur="2.6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.7;0" dur="2.6s" repeatCount="indefinite"/></circle>')
    o.append(
        f'<g transform="translate(38.5 74.5) scale(0.80)">'
        f'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.1 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.9.7 2.8a2 2 0 0 1-.4 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.4 1.8.6 2.8.7a2 2 0 0 1 1.7 2z" '
        f'fill="none" stroke="{T}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/></g>'
    )
    o.append(f'<rect x="18" y="114" width="60" height="15" rx="7.5" fill="rgba(251,113,133,0.16)" stroke="rgba(251,113,133,0.48)" stroke-width="0.9"/>')
    o.append(f'<text x="48" y="124.5" font-size="8.0" text-anchor="middle" fill="{W}" class="m" data-call-timer>00:00</text>')

    # Center: AI Voice Core with live equalizer bars
    o.append(ai_hex(150, 96, 25, pid, label=""))
    for bx, h1, h2, dur in ((140, 6, 15, 1.1), (145, 12, 5, 0.9), (150, 8, 18, 1.3), (155, 14, 6, 1.0), (160, 5, 13, 1.2)):
        o.append(f'<rect x="{bx - 1.3:.1f}" y="{96 - h1/2:.1f}" width="2.6" height="{h1}" rx="1.3" fill="url(#{pid}g)">'
                 f'<animate attributeName="height" values="{h1};{h2};{h1}" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{96 - h1/2:.1f};{96 - h2/2:.1f};{96 - h1/2:.1f}" dur="{dur}s" repeatCount="indefinite"/></rect>')

    # Top-right card: Calendar with lighting booked slot
    o.append(glass_card(214, 24, 76, 68, pid, rx=11, stroke="rgba(124,92,252,0.45)"))
    o.append(f'<line x1="214" y1="42" x2="290" y2="42" stroke="{L1}" stroke-width="1"/>')
    o.append(f'<circle cx="225" cy="33" r="2.2" fill="{P}"/><circle cx="233" cy="33" r="2.2" fill="{C}" fill-opacity="0.6"/>')
    o.append(f'<text x="281" y="36" font-size="8" text-anchor="end" fill="{T2}" class="m">14:00</text>')
    for row in range(2):
        for col in range(3):
            cx_ = 223 + col * 20
            cy_ = 50 + row * 18
            if row == 0 and col == 1:
                o.append(f'<rect x="{cx_}" y="{cy_}" width="16" height="12" rx="3.5" fill="url(#{pid}g)">'
                         f'<animate attributeName="opacity" values="0.45;1;1;0.45" keyTimes="0;0.38;0.85;1" dur="4.2s" repeatCount="indefinite"/></rect>')
                o.append(f'<path d="M{cx_+4.5} {cy_+6.2}l2.3 2.3 4.8-5" fill="none" stroke="#0b0d17" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
            else:
                o.append(f'<rect x="{cx_}" y="{cy_}" width="16" height="12" rx="3.5" fill="rgba(255,255,255,0.03)" stroke="{L1}" stroke-width="0.8"/>')

    # Bottom-right card: SMS confirmation pill
    o.append(glass_card(214, 110, 76, 56, pid, rx=11, stroke="rgba(45,212,191,0.42)"))
    o.append(f'<circle cx="230" cy="128" r="7" fill="rgba(45,212,191,0.16)" stroke="{G}" stroke-width="1.2"/>')
    o.append(f'<path d="M227 128.3l2.2 2.2 4.2-4.6" fill="none" stroke="{G}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<text x="243" y="131" font-size="8.5" font-weight="600" fill="{G}" class="m">SMS</text>')
    o.append(f'<line x1="224" y1="145" x2="276" y2="145" stroke="{T2}" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/>')
    o.append(f'<line x1="224" y1="153" x2="258" y2="153" stroke="{T3}" stroke-opacity="0.4" stroke-width="2" stroke-linecap="round"/>')

    o.append(glow_packet(p_in, dur=4.2, begin=0.0, fill="#38bdf8", r=2.5, key_times="0;0.1;0.35;0.42;1"))
    o.append(glow_packet(p_cal, dur=4.2, begin=1.3, fill="#a890ff", r=2.5, key_times="0;0.1;0.45;0.55;1"))
    o.append(glow_packet(p_sms, dur=4.2, begin=1.6, fill="#2dd4bf", r=2.5, key_times="0;0.1;0.45;0.55;1"))
    return sys_wrap(pid, "Missed call answered by AI, creating a booked calendar slot and SMS confirmation", "".join(o))


def sys_invoice():
    pid = "tb2_"
    o = []
    o.append(f'<circle cx="150" cy="96" r="68" fill="url(#{pid}halo)"/>')
    p_in = "M88 96 H125"
    p_out = "M175 96 H212"
    for d in (p_in, p_out):
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 4"/>')

    # Left card: PDF Invoice with live OCR scan line
    o.append(glass_card(10, 40, 78, 112, pid, rx=11, stroke="rgba(56,189,248,0.42)"))
    o.append(f'<rect x="20" y="51" width="24" height="12" rx="4" fill="rgba(56,189,248,0.16)" stroke="{C}" stroke-width="0.8"/>')
    o.append(f'<text x="32" y="59.8" font-size="7.5" text-anchor="middle" fill="{C}" class="m">PDF</text>')
    for ry, rw, col in ((74, 52, T2), (86, 40, T3), (98, 56, T2), (112, 34, C), (124, 50, PT)):
        o.append(f'<rect x="20" y="{ry}" width="{rw}" height="4" rx="2" fill="{col}" fill-opacity="0.55"/>')
    o.append(f'<line x1="20" y1="138" x2="78" y2="138" stroke="{L2}" stroke-width="1"/>')
    o.append(f'<text x="78" y="147" font-size="7.5" text-anchor="end" fill="{T2}" class="m" data-i18n="tb_vat">25% VAT</text>')
    o.append(f'<rect x="14" y="68" width="70" height="2.2" rx="1" fill="{C}" fill-opacity="0.9">'
             f'<animate attributeName="y" values="68;134;68" dur="3.8s" repeatCount="indefinite"/></rect>')

    o.append(ai_hex(150, 96, 25, pid, label="AI"))

    # Right card: Balanced Accounting Ledger
    o.append(glass_card(212, 40, 78, 112, pid, rx=11, stroke="rgba(45,212,191,0.42)"))
    o.append(f'<line x1="212" y1="60" x2="290" y2="60" stroke="{L1}" stroke-width="1"/>')
    o.append(f'<text x="222" y="53.5" font-size="8" fill="{T2}" class="m" data-i18n="tb_ledger">LEDGER</text>')
    for idx, ry in enumerate((69, 88, 107)):
        if idx == 1:
            o.append(f'<rect x="219" y="{ry - 3}" width="64" height="16" rx="4" fill="rgba(45,212,191,0.14)" stroke="{G}" stroke-opacity="0.55" stroke-width="0.9">'
                     f'<animate attributeName="opacity" values="0.45;1;1;0.45" keyTimes="0;0.45;0.88;1" dur="4s" repeatCount="indefinite"/></rect>')
        o.append(f'<line x1="224" y1="{ry + 5}" x2="258" y2="{ry + 5}" stroke="{T if idx == 1 else T3}" stroke-opacity="{0.85 if idx == 1 else 0.4}" stroke-width="2" stroke-linecap="round"/>')
        o.append(f'<circle cx="273" cy="{ry + 5}" r="3.5" fill="{G if idx <= 1 else L2}" fill-opacity="{0.9 if idx == 1 else 0.45}"/>')
    o.append(f'<rect x="220" y="130" width="62" height="15" rx="7.5" fill="rgba(45,212,191,0.16)" stroke="{G}" stroke-width="0.9"/>')
    o.append(f'<path d="M230 137.5l2.2 2.2 4.3-4.6" fill="none" stroke="{G}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<text x="242" y="140.5" font-size="7.8" fill="{G}" class="m" data-i18n="tb_matched">MATCHED</text>')

    o.append(glow_packet(p_in, dur=4.0, begin=0.0, fill="#38bdf8", r=2.5, key_times="0;0.1;0.42;0.48;1"))
    o.append(glow_packet(p_out, dur=4.0, begin=1.6, fill="#2dd4bf", r=2.5, key_times="0;0.1;0.45;0.55;1"))
    return sys_wrap(pid, "A scanned PDF invoice extracted by AI and posted to the accounting ledger", "".join(o))


def sys_reviews():
    pid = "tb3_"
    o = []
    o.append(f'<circle cx="150" cy="96" r="68" fill="url(#{pid}halo)"/>')
    p_in = "M86 96 H125"
    p_out = "M175 96 H212"
    for d in (p_in, p_out):
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 4"/>')

    # Left card: Completed job ticket
    o.append(glass_card(10, 52, 76, 88, pid, rx=12, stroke="rgba(56,189,248,0.40)"))
    o.append(f'<circle cx="48" cy="84" r="16" fill="rgba(56,189,248,0.14)" stroke="{C}" stroke-width="1.4"/>')
    o.append(f'<path d="M40.5 84.5l5 5 10.5-11" fill="none" stroke="{T}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<rect x="22" y="113" width="52" height="16" rx="8" fill="rgba(56,189,248,0.14)" stroke="rgba(56,189,248,0.4)" stroke-width="0.9"/>')
    o.append(f'<text x="48" y="124" font-size="8" text-anchor="middle" fill="{C}" class="m" data-i18n="tb_done">JOB DONE</text>')

    o.append(ai_hex(150, 96, 25, pid, label="AI"))

    # Right card: Public 5-star review card
    o.append(glass_card(212, 42, 78, 108, pid, rx=12, stroke="rgba(124,92,252,0.5)"))
    o.append(f'<rect x="227" y="53" width="48" height="17" rx="8.5" fill="rgba(124,92,252,0.22)" stroke="{PT}" stroke-opacity="0.6" stroke-width="0.9"/>')
    o.append(f'<text x="251" y="64.5" font-size="9" font-weight="600" text-anchor="middle" fill="{T}" class="m">4.9 ★</text>')
    for i in range(5):
        sx = 224 + i * 13.5
        t1 = 0.25 + i * 0.10
        t2 = t1 + 0.06
        o.append(f'<polygon points="{star_pts(sx, 88, 5.4)}" fill="url(#{pid}gt)">'
                 f'<animate attributeName="opacity" values="0.22;0.22;1;1;0.22" keyTimes="0;{t1:.2f};{t2:.2f};0.90;1" dur="4.5s" repeatCount="indefinite"/></polygon>')
    o.append(f'<line x1="224" y1="108" x2="278" y2="108" stroke="{T2}" stroke-opacity="0.6" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'<line x1="224" y1="118" x2="270" y2="118" stroke="{T3}" stroke-opacity="0.45" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'<line x1="224" y1="128" x2="254" y2="128" stroke="{T3}" stroke-opacity="0.35" stroke-width="2.2" stroke-linecap="round"/>')

    o.append(glow_packet(p_in, dur=4.5, begin=0.0, fill="#38bdf8", r=2.5, key_times="0;0.1;0.35;0.42;1"))
    o.append(glow_packet(p_out, dur=4.5, begin=1.2, fill="#a890ff", r=2.5, key_times="0;0.1;0.45;0.55;1"))
    return sys_wrap(pid, "A completed job automatically triggers a five-star public review", "".join(o))


def sys_ads():
    pid = "tb4_"
    o = []
    o.append(f'<circle cx="150" cy="96" r="68" fill="url(#{pid}halo)"/>')
    p_in = "M88 96 H125"
    p_out = "M175 96 H212"
    for d in (p_in, p_out):
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 4"/>')

    # Left card: Unbalanced ad spend bars
    o.append(glass_card(10, 44, 78, 104, pid, rx=12, stroke="var(--svg-stroke)"))
    o.append(f'<text x="20" y="60" font-size="7.8" fill="{T3}" class="m" data-i18n="tb_spend">SPEND</text>')
    o.append(f'<line x1="20" y1="130" x2="78" y2="130" stroke="{L2}" stroke-width="1"/>')
    o.append(f'<rect x="24" y="102" width="12" height="28" rx="3" fill="{C}" fill-opacity="0.75"/>')
    o.append(f'<rect x="43" y="72" width="12" height="58" rx="3" fill="{W}" fill-opacity="0.8">'
             f'<animate attributeName="opacity" values="0.85;0.28;0.28;0.85" keyTimes="0;0.45;0.85;1" dur="4.4s" repeatCount="indefinite"/></rect>')
    o.append(f'<rect x="62" y="114" width="12" height="16" rx="3" fill="{T3}" fill-opacity="0.45"/>')

    o.append(ai_hex(150, 96, 25, pid, label="AI"))

    # Right card: Shifted budget + rising ROAS sparkline
    o.append(glass_card(212, 44, 78, 104, pid, rx=12, stroke="rgba(45,212,191,0.45)"))
    o.append(f'<text x="222" y="60" font-size="7.8" fill="{G}" class="m">ROAS ↑</text>')
    o.append(f'<path d="M222 104 C236 102, 244 88, 256 84 C266 80, 272 72, 280 68" fill="none" stroke="url(#{pid}gt)" stroke-width="2" stroke-linecap="round"/>')
    o.append(f'<circle cx="280" cy="68" r="3.2" fill="{G}">'
             f'<animate attributeName="r" values="2.8;4.5;2.8" dur="2.2s" repeatCount="indefinite"/></circle>')
    for sy, sx1, sx2, col in ((118, 232, 272, P), (132, 266, 236, C)):
        o.append(f'<line x1="222" y1="{sy}" x2="280" y2="{sy}" stroke="{L2}" stroke-width="2.2" stroke-linecap="round"/>')
        o.append(f'<circle cx="{sx1}" cy="{sy}" r="4.2" fill="{col}" stroke="#0b0d17" stroke-width="1.2">'
                 f'<animate attributeName="cx" values="{sx1};{sx2};{sx2};{sx1}" keyTimes="0;0.42;0.85;1" dur="4.4s" repeatCount="indefinite"/></circle>')

    o.append(glow_packet(p_in, dur=4.4, begin=0.0, fill="#fb7185", r=2.4, key_times="0;0.1;0.4;0.46;1"))
    o.append(glow_packet(p_out, dur=4.4, begin=1.4, fill="#2dd4bf", r=2.5, key_times="0;0.1;0.45;0.55;1"))
    return sys_wrap(pid, "Ad spend automatically rebalanced from low performers to converting campaigns", "".join(o))


SYS_FIGS = {"call": sys_call(), "invoice": sys_invoice(), "reviews": sys_reviews(), "ads": sys_ads()}


# =============================================================================
# PART 2: 11 SERVICE FIGURES (sfig, viewBox 0 0 320 128)
# =============================================================================

def s_wrap(pid, label, body):
    return (
        f'<svg class="sfig" viewBox="0 0 320 128" role="img" aria-label="{label}">'
        + common_defs(pid)
        + body
        + '</svg>'
    )


def fig_missed_call():
    pid = "sf01_"
    o = []
    o.append(f'<circle cx="160" cy="68" r="56" fill="url(#{pid}halo)"/>')
    o.append(f'<path d="M68 68 H134 M186 68 H248" stroke="url(#{pid}g)" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 4"/>')
    o.append(glow_packet("M68 68 H134", dur=5.6, begin=0.0, fill="#38bdf8", r=2.6, key_times="0;0.08;0.42;0.48;1"))
    o.append(glow_packet("M186 68 H248", dur=5.6, begin=2.3, fill="#2dd4bf", r=2.6, key_times="0;0.08;0.44;0.52;1"))

    o.append(glass_card(24, 44, 44, 48, pid, rx=11, stroke="rgba(251,113,133,0.42)"))
    o.append(f'<circle cx="46" cy="68" r="12" fill="rgba(251,113,133,0.12)" stroke="{W}" stroke-opacity="0.55" stroke-width="1.2"/>')
    o.append(f'<circle cx="46" cy="68" r="12" fill="none" stroke="{W}" stroke-width="1">'
             f'<animate attributeName="r" values="12;21" dur="2.6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.7;0" dur="2.6s" repeatCount="indefinite"/></circle>')
    o.append(f'<g transform="translate(38.5 60.5) scale(0.62)"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.1 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.9.7 2.8a2 2 0 0 1-.4 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.4 1.8.6 2.8.7a2 2 0 0 1 1.7 2z" fill="none" stroke="{T}" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/></g>')
    o.append(cap(46, 110, "Missed call", "f_mc_s1", size=10, fill=T2))

    o.append(glass_card(94, 10, 132, 26, pid, rx=9, stroke="rgba(124,92,252,0.45)"))
    o.append(f'<circle cx="107" cy="23" r="3" fill="{C}"><animate attributeName="opacity" values="1;0.35;1" dur="1.8s" repeatCount="indefinite"/></circle>')
    o.append(cap(166, 26.8, "Thursday 14:00?", "f_mc_bub", size=10, fill=T, weight="500"))
    o.append(f'<line x1="160" y1="36" x2="160" y2="43" stroke="{PT}" stroke-opacity="0.6" stroke-width="1.2"/>')

    o.append(ai_hex(160, 68, 22, pid, label="AI"))
    o.append(cap(160, 110, "Agent answers", "f_mc_s2", size=10, fill=T))

    o.append(glass_card(248, 44, 52, 48, pid, rx=10, stroke="rgba(45,212,191,0.45)"))
    o.append(f'<line x1="248" y1="58" x2="300" y2="58" stroke="{L1}" stroke-width="1"/>')
    o.append(f'<line x1="262" y1="40" x2="262" y2="47" stroke="{T2}" stroke-width="1.6" stroke-linecap="round"/>')
    o.append(f'<line x1="286" y1="40" x2="286" y2="47" stroke="{T2}" stroke-width="1.6" stroke-linecap="round"/>')
    o.append(f'<rect x="256" y="65" width="36" height="19" rx="5" fill="rgba(45,212,191,0.18)" stroke="{G}" stroke-width="1.1">'
             f'<animate attributeName="opacity" values="0.45;1;1;0.45" keyTimes="0;0.48;0.88;1" dur="5.6s" repeatCount="indefinite"/></rect>')
    o.append(f'<path d="M268 74.8l3.5 3.5 7.5-7.8" fill="none" stroke="{G}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(274, 110, "Job booked", "f_mc_s3", size=10, fill=G))

    return s_wrap(pid, "A missed call is answered by the agent, which books a time in the calendar", "".join(o))


def fig_local():
    pid = "sf02_"
    o = []
    o.append(glass_card(8, 10, 134, 108, pid, rx=10, stroke="var(--svg-stroke)"))
    o.append(f'<rect x="14" y="16" width="122" height="36" rx="7" fill="rgba(124,92,252,0.16)" stroke="{P}" stroke-opacity="0.55" stroke-width="1"/>')
    o.append(cap(128, 28, "Local Pack", "f_loc_pack", size=8.8, fill=PT, anchor="end", cls="m"))

    for ry, lbl in ((28, "#1"), (50, "#5"), (72, "#10"), (92, "#15"), (110, "#20")):
        o.append(cap(22, ry, lbl, size=8.2, fill=T3, anchor="start", cls="m"))
        o.append(f'<line x1="42" y1="{ry - 3}" x2="128" y2="{ry - 3}" stroke="{L1}" stroke-opacity="0.45" stroke-width="0.8"/>')

    o.append(f'<path d="M84 86 L84 42" stroke="url(#{pid}gt)" stroke-width="1.5" stroke-dasharray="2 3" stroke-opacity="0.65"/>')
    o.append(
        f'<g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -45;0 -45" keyTimes="0;0.18;0.56;1" dur="7s" repeatCount="indefinite"/>'
        f'<rect x="46" y="76" width="84" height="17" rx="5" fill="url(#{pid}g)"/>'
        f'<text x="88" y="88" font-size="9.5" font-weight="600" text-anchor="middle" fill="#ffffff" data-i18n="f_loc_you">Your site</text>'
        f'</g>'
    )

    o.append(glass_card(150, 10, 162, 54, pid, rx=9, stroke="rgba(124,92,252,0.45)"))
    o.append(f'<circle cx="166" cy="26" r="9" fill="url(#{pid}g)"/>')
    o.append(cap(166, 29.5, "3", size=9.5, fill="#ffffff", weight="700", cls="m"))
    o.append(cap(181, 24, "Google Local Pack", "f_loc_p1", size=9.6, fill=T, anchor="start", weight="600"))
    o.append(cap(181, 36.5, "4.9 ★ · 68 reviews", "f_loc_rev", size=8.6, fill=C, anchor="start", cls="m"))
    o.append(f'<line x1="158" y1="45" x2="304" y2="45" stroke="{L1}" stroke-width="0.8"/>')
    o.append(cap(160, 57, "Before: #14, page 2", "f_loc_b2", size=8.4, fill=T3, anchor="start", cls="m"))

    o.append(glass_card(150, 70, 162, 22, pid, rx=7, stroke="rgba(56,189,248,0.38)"))
    o.append(f'<polygon points="{star_pts(163, 81, 4.8, 2.0)}" fill="{C}"/>')
    o.append(cap(175, 84.5, "Cited by AI answers", "f_loc_p2", size=9.2, fill=T2, anchor="start"))

    o.append(glass_card(150, 96, 162, 22, pid, rx=7, stroke="rgba(45,212,191,0.38)"))
    o.append(f'<circle cx="163" cy="107" r="4.8" fill="none" stroke="{G}" stroke-width="1.1"/>')
    o.append(f'<circle cx="163" cy="107" r="2" fill="{G}"/>')
    o.append(cap(175, 110.5, "Tight-radius local ads", "f_loc_p3", size=9.2, fill=T2, anchor="start"))

    return s_wrap(pid, "The listing moves from position 14 up into the top three local results", "".join(o))


def fig_marketing():
    pid = "sf03_"
    o = []
    o.append(f'<circle cx="160" cy="68" r="54" fill="url(#{pid}halo)"/>')
    o.append(f'<path d="M68 68 H138 M182 68 H252" stroke="url(#{pid}g)" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 4"/>')
    o.append(glow_packet("M68 68 H138", dur=5.6, begin=0.0, fill="#38bdf8", r=2.6, key_times="0;0.08;0.42;0.48;1"))
    o.append(glow_packet("M182 68 H252", dur=5.6, begin=2.3, fill="#2dd4bf", r=2.6, key_times="0;0.08;0.44;0.52;1"))

    o.append(glass_card(24, 42, 44, 52, pid, rx=9, stroke="rgba(56,189,248,0.42)"))
    for yy, ww in ((56, 26), (65, 20), (74, 24)):
        o.append(f'<line x1="33" y1="{yy}" x2="{33 + ww}" y2="{yy}" stroke="{T2}" stroke-opacity="0.7" stroke-width="1.8" stroke-linecap="round"/>')
    o.append(f'<rect x="33" y="81" width="16" height="5" rx="2.5" fill="{C}"/>')
    o.append(cap(46, 112, "Enquiry", "f3_s1", size=10, fill=T2))

    o.append(glass_card(116, 12, 88, 25, pid, rx=8, stroke="rgba(124,92,252,0.48)"))
    o.append(f'<line x1="126" y1="21" x2="158" y2="21" stroke="{T2}" stroke-opacity="0.6" stroke-width="1.8" stroke-linecap="round"/>')
    o.append(f'<line x1="126" y1="28" x2="148" y2="28" stroke="{T3}" stroke-opacity="0.5" stroke-width="1.6" stroke-linecap="round"/>')
    o.append(cap(196, 28, "60 s", size=9.8, fill=PT, anchor="end", cls="m", weight="600"))
    o.append(f'<line x1="160" y1="37" x2="160" y2="46" stroke="{PT}" stroke-opacity="0.55" stroke-width="1.2"/>')
    o.append(f'<circle cx="160" cy="68" r="20" fill="url(#{pid}card)" stroke="url(#{pid}g)" stroke-width="1.6"/>')
    o.append(f'<path d="M150 63h20v12h-12l-4 3.5V75h-4z" fill="rgba(124,92,252,0.2)" stroke="{T}" stroke-width="1.3" stroke-linejoin="round"/>')
    o.append(cap(160, 112, "Reply", "f3_s2", size=10, fill=T))

    o.append(glass_card(249, 18, 46, 20, pid, rx=10, stroke="rgba(45,212,191,0.42)"))
    o.append(cap(272, 31.5, "3 d", size=9.5, fill=G, cls="m", weight="600"))
    o.append(f'<line x1="272" y1="38" x2="272" y2="47" stroke="{G}" stroke-opacity="0.45" stroke-width="1.1"/>')
    o.append(f'<circle cx="272" cy="68" r="20" fill="url(#{pid}card)" stroke="url(#{pid}gt)" stroke-width="1.6"/>')
    o.append(f'<path d="M264 68.5l5 5 11-11.5" fill="none" stroke="{G}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(272, 112, "Follow-up", "f3_s3", size=10, fill=G))

    return s_wrap(pid, "An enquiry, an automatic reply and a follow-up", "".join(o))


def fig_workflow():
    pid = "sf04_"
    o = []
    o.append(f'<circle cx="160" cy="66" r="54" fill="url(#{pid}halo)"/>')
    loop_d = "M160 28 L234 90 L86 90 Z"
    o.append(f'<path d="{loop_d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.42" stroke-width="1.5" stroke-dasharray="3 4"/>')
    o.append(glow_packet(loop_d, dur=6.0, begin=0.0, fill="#38bdf8", r=2.8, key_times="0;0.05;0.92;0.98;1"))
    o.append(glow_packet(loop_d, dur=6.0, begin=3.0, fill="#a890ff", r=2.3, key_times="0;0.05;0.92;0.98;1"))

    o.append(glass_card(140, 10, 40, 36, pid, rx=9, stroke="rgba(56,189,248,0.48)"))
    for yy in (21, 27, 33):
        o.append(f'<line x1="150" y1="{yy}" x2="170" y2="{yy}" stroke="{C}" stroke-width="1.5" stroke-linecap="round"/>')
    o.append(cap(190, 31, "Order in", "f4_s1", size=10, fill=T, anchor="start"))

    o.append(glass_card(214, 72, 40, 36, pid, rx=9, stroke="rgba(124,92,252,0.52)"))
    o.append(f'<rect x="225" y="80" width="18" height="20" rx="2.5" fill="none" stroke="{PT}" stroke-width="1.3"/>')
    o.append(f'<line x1="229" y1="87" x2="239" y2="87" stroke="{T2}" stroke-width="1.2"/>')
    o.append(f'<line x1="229" y1="93" x2="236" y2="93" stroke="{PT}" stroke-width="1.2"/>')
    o.append(cap(262, 93, "Invoice", "f4_s2", size=10, fill=T2, anchor="start"))

    o.append(glass_card(66, 72, 40, 36, pid, rx=9, stroke="rgba(45,212,191,0.52)"))
    o.append(f'<path d="M79 90.5l4.8 4.8 9.2-9.8" fill="none" stroke="{G}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(58, 93, "Done", "f4_s3", size=10, fill=G, anchor="end"))

    return s_wrap(pid, "Three stations in a loop: order in, invoice, done", "".join(o))


def fig_agents():
    pid = "sf05_"
    o = []
    o.append(f'<circle cx="152" cy="64" r="56" fill="url(#{pid}halo)"/>')
    p_in = "M72 64 H122"
    p_done = "M180 54 C202 52, 206 38, 224 38"
    p_ask = "M180 74 C202 76, 206 90, 224 90"
    for d in (p_in, p_done, p_ask):
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.42" stroke-width="1.4" stroke-dasharray="3 4"/>')

    o.append(glass_card(14, 44, 58, 40, pid, rx=10, stroke="rgba(56,189,248,0.45)"))
    o.append(f'<circle cx="30" cy="64" r="7" fill="none" stroke="{C}" stroke-width="1.2"/>')
    o.append(f'<circle cx="30" cy="64" r="2.6" fill="{C}"/>')
    o.append(cap(42, 67.5, "Goal", "f5_s1", size=10, fill=T, anchor="start"))

    o.append(f'<circle cx="152" cy="64" r="32" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="4 4"/>')
    o.append(f'<circle cx="184" cy="64" r="3" fill="{C}"><animateTransform attributeName="transform" type="rotate" from="0 152 64" to="360 152 64" dur="5.5s" repeatCount="indefinite"/></circle>')
    o.append(f'<circle cx="120" cy="64" r="2.4" fill="{PT}"><animateTransform attributeName="transform" type="rotate" from="180 152 64" to="540 152 64" dur="5.5s" repeatCount="indefinite"/></circle>')
    o.append(ai_hex(152, 64, 21, pid, label="AI"))
    o.append(cap(152, 114, "runs on its own", "f5_s2", size=9.5, fill=T3, cls="m"))

    o.append(glass_card(224, 22, 82, 32, pid, rx=10, stroke="rgba(45,212,191,0.48)"))
    o.append(f'<circle cx="240" cy="38" r="7.5" fill="rgba(45,212,191,0.16)" stroke="{G}" stroke-width="1.2"/>')
    o.append(f'<path d="M236.8 38.2l2.3 2.3 4.5-4.8" fill="none" stroke="{G}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(254, 41.5, "Done", "f5_s3", size=10, fill=G, anchor="start"))

    o.append(glass_card(224, 74, 82, 32, pid, rx=10, stroke="rgba(168,144,255,0.45)"))
    o.append(f'<circle cx="240" cy="90" r="7.5" fill="rgba(124,92,252,0.16)" stroke="{PT}" stroke-width="1.2"/>')
    o.append(cap(240, 93.5, "?", size=9.5, fill=PT, weight="700"))
    o.append(cap(254, 93.5, "Ask", "f5_s4", size=10, fill=T2, anchor="start"))

    o.append(glow_packet(p_in, dur=5.0, begin=0.0, fill="#38bdf8", r=2.4, key_times="0;0.08;0.42;0.5;1"))
    o.append(glow_packet(p_done, dur=5.0, begin=1.8, fill="#2dd4bf", r=2.5, key_times="0;0.08;0.44;0.52;1"))
    o.append(glow_packet(p_ask, dur=5.0, begin=3.1, fill="#a890ff", r=2.2, key_times="0;0.08;0.44;0.52;1"))

    return s_wrap(pid, "A goal handed to an agent that runs it and returns the result", "".join(o))


def fig_digital():
    pid = "sf06_"
    o = []
    o.append(f'<circle cx="164" cy="60" r="54" fill="url(#{pid}halo)"/>')

    ys = (22, 46, 70, 94)
    icons = ("mail", "cal", "db", "doc")
    for idx, (ty, ic) in enumerate(zip(ys, icons)):
        d = f"M58 {ty} C96 {ty}, 110 60, 140 60"
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.38" stroke-width="1.2"/>')
        o.append(glow_packet(d, dur=4.4, begin=round(idx * 0.9, 2), fill="#38bdf8" if idx % 2 == 0 else "#a890ff", r=2.1))
        o.append(glass_card(24, ty - 9, 34, 18, pid, rx=5, stroke="var(--svg-stroke)"))
        if ic == "mail":
            o.append(f'<path d="M34 {ty-4}h14v8h-14z M34 {ty-4}l7 5 7-5" fill="none" stroke="{C}" stroke-width="1.1"/>')
        elif ic == "cal":
            o.append(f'<rect x="35" y="{ty-4}" width="12" height="8" rx="1.5" fill="none" stroke="{PT}" stroke-width="1.1"/><line x1="35" y1="{ty-1}" x2="47" y2="{ty-1}" stroke="{PT}" stroke-width="1"/>')
        elif ic == "db":
            o.append(f'<ellipse cx="41" cy="{ty-3}" rx="6" ry="2.2" fill="none" stroke="{G}" stroke-width="1.1"/><path d="M35 {ty-3}v6c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2v-6" fill="none" stroke="{G}" stroke-width="1.1"/>')
        else:
            o.append(f'<line x1="35" y1="{ty-2}" x2="47" y2="{ty-2}" stroke="{T2}" stroke-width="1.3"/><line x1="35" y1="{ty+2}" x2="43" y2="{ty+2}" stroke="{T3}" stroke-width="1.3"/>')

    o.append(ai_hex(164, 60, 22, pid, label="AI"))

    p_out = "M186 60 H224"
    o.append(f'<path d="{p_out}" fill="none" stroke="url(#{pid}gt)" stroke-opacity="0.55" stroke-width="1.5" stroke-dasharray="3 3"/>')
    o.append(glow_packet(p_out, dur=3.4, begin=0.6, fill="#2dd4bf", r=2.5))

    o.append(glass_card(224, 24, 82, 72, pid, rx=10, stroke="rgba(45,212,191,0.45)"))
    o.append(f'<circle cx="236" cy="36" r="2.2" fill="{G}"/><circle cx="244" cy="36" r="2.2" fill="{C}" fill-opacity="0.5"/>')
    o.append(f'<line x1="224" y1="44" x2="306" y2="44" stroke="{L1}" stroke-width="0.9"/>')
    o.append(f'<rect x="248" y="51" width="48" height="12" rx="6" fill="rgba(124,92,252,0.24)" stroke="{PT}" stroke-opacity="0.45" stroke-width="0.8"/>')
    o.append(f'<line x1="256" y1="57" x2="288" y2="57" stroke="{T}" stroke-opacity="0.7" stroke-width="1.6" stroke-linecap="round"/>')
    o.append(f'<rect x="234" y="70" width="58" height="16" rx="6" fill="rgba(45,212,191,0.16)" stroke="{G}" stroke-opacity="0.5" stroke-width="0.8"/>')
    o.append(f'<line x1="242" y1="76" x2="282" y2="76" stroke="{G}" stroke-width="1.6" stroke-linecap="round"/>')
    o.append(f'<line x1="242" y1="81" x2="268" y2="81" stroke="{T2}" stroke-opacity="0.65" stroke-width="1.5" stroke-linecap="round"/>')

    o.append(cap(62, 118, "Connected tools", "f6_l", size=10, fill=T2))
    o.append(cap(265, 118, "One chat", "f6_r", size=10, fill=G))

    return s_wrap(pid, "Four tools feed one AI core that answers in a single chat", "".join(o))


def fig_pipelines():
    pid = "sf07_"
    o = []
    o.append(f'<circle cx="152" cy="58" r="50" fill="url(#{pid}chalo)"/>')

    ys = (20, 39, 58, 77, 96)
    colors = (C, PT, W, C, G)
    for idx, (sy, col) in enumerate(zip(ys, colors)):
        d = f"M32 {sy} C74 {sy}, 92 58, 128 58"
        o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="0.35" stroke-width="1.2"/>')
        o.append(glow_packet(d, dur=4.2, begin=round(idx * 0.72, 2), fill=col, r=2.0))
        o.append(f'<circle cx="28" cy="{sy}" r="4.5" fill="url(#{pid}card)" stroke="{col}" stroke-width="1.3"/>')

    o.append(f'<polygon points="128,36 168,48 168,68 128,80" fill="url(#{pid}card)" stroke="url(#{pid}g)" stroke-width="1.4"/>')
    o.append(f'<line x1="138" y1="50" x2="158" y2="54" stroke="{C}" stroke-opacity="0.6" stroke-width="1.2"/>')
    o.append(f'<line x1="138" y1="58" x2="158" y2="58" stroke="{PT}" stroke-opacity="0.8" stroke-width="1.4"/>')
    o.append(f'<line x1="138" y1="66" x2="158" y2="62" stroke="{G}" stroke-opacity="0.6" stroke-width="1.2"/>')

    p_out = "M168 58 H204"
    o.append(f'<path d="{p_out}" fill="none" stroke="url(#{pid}gt)" stroke-width="1.6"/>')
    o.append(glow_packet(p_out, dur=2.6, begin=0.4, fill="#2dd4bf", r=2.5))

    o.append(glass_card(204, 22, 102, 74, pid, rx=9, stroke="rgba(45,212,191,0.48)"))
    o.append(f'<rect x="205" y="23" width="100" height="16" rx="8" fill="rgba(45,212,191,0.12)"/>')
    o.append(f'<line x1="204" y1="39" x2="306" y2="39" stroke="{L2}" stroke-width="0.9"/>')
    o.append(f'<line x1="238" y1="23" x2="238" y2="95" stroke="{L1}" stroke-width="0.8"/>')
    o.append(f'<line x1="272" y1="23" x2="272" y2="95" stroke="{L1}" stroke-width="0.8"/>')
    for r_i, ry in enumerate((48, 63, 78)):
        o.append(f'<line x1="204" y1="{ry + 9}" x2="306" y2="{ry + 9}" stroke="{L1}" stroke-opacity="0.5" stroke-width="0.8"/>')
        o.append(f'<rect x="212" y="{ry}" width="18" height="4" rx="2" fill="{C}" fill-opacity="0.7"/>')
        o.append(f'<rect x="246" y="{ry}" width="18" height="4" rx="2" fill="{T2}" fill-opacity="0.55"/>')
        o.append(f'<rect x="280" y="{ry}" width="18" height="4" rx="2" fill="{G}" fill-opacity="{0.9 if r_i == 0 else 0.55}"/>')

    o.append(cap(62, 118, "5 raw sources", "f7_l", size=10, fill=T2))
    o.append(cap(255, 118, "1 clean table", "f7_r", size=10, fill=G))

    return s_wrap(pid, "Five raw sources funnelled into one clean table", "".join(o))


def fig_cost():
    pid = "sf08_"
    o = []
    o.append(f'<circle cx="195" cy="70" r="56" fill="url(#{pid}halo)"/>')
    for gy in (32, 56, 80, 100):
        o.append(f'<line x1="24" y1="{gy}" x2="296" y2="{gy}" stroke="{L1}" stroke-opacity="{0.8 if gy == 100 else 0.35}" stroke-width="1"/>')

    o.append(f'<rect x="44" y="28" width="64" height="72" rx="7" fill="rgba(251,113,133,0.14)" stroke="rgba(251,113,133,0.55)" stroke-width="1.3"/>')
    o.append(cap(76, 21, "18.000 kr", size=10, fill=T2, cls="m", weight="600"))
    o.append(cap(76, 116, "Before", "f8_b", size=10, fill=T3))

    drop_d = "M114 38 C142 38, 146 72, 168 72"
    o.append(f'<path d="{drop_d}" fill="none" stroke="url(#{pid}gt)" stroke-width="1.8" stroke-dasharray="3 3"/>')
    o.append(glow_packet(drop_d, dur=3.8, begin=0.0, fill="#2dd4bf", r=2.6))

    o.append(f'<rect x="172" y="74" width="64" height="26" rx="7" fill="url(#{pid}gt)" fill-opacity="0.28" stroke="{G}" stroke-width="1.5"/>')
    o.append(cap(204, 67, "6.200 kr", size=10, fill=G, cls="m", weight="600"))
    o.append(cap(204, 116, "After", "f8_a", size=10, fill=G))

    o.append(glass_card(244, 38, 60, 28, pid, rx=14, stroke="rgba(45,212,191,0.65)", sw=1.3))
    o.append(cap(274, 56, "−65%", size=11.5, fill=G, cls="m", weight="700"))

    return s_wrap(pid, "The monthly bill drops from 18.000 to 6.200 kr", "".join(o))


def fig_hosting():
    pid = "sf09_"
    o = []
    o.append(f'<circle cx="114" cy="64" r="52" fill="url(#{pid}chalo)"/>')

    o.append(glass_card(16, 26, 52, 76, pid, rx=9, stroke="rgba(56,189,248,0.45)"))
    for idx, yy in enumerate((42, 62, 82)):
        o.append(f'<rect x="23" y="{yy - 7}" width="38" height="13" rx="3" fill="rgba(255,255,255,0.03)" stroke="{L1}" stroke-width="0.9"/>')
        o.append(f'<line x1="28" y1="{yy}" x2="46" y2="{yy}" stroke="{T3}" stroke-width="1.5" stroke-linecap="round"/>')
        o.append(f'<circle cx="55" cy="{yy}" r="2.2" fill="{G if idx < 2 else C}">'
                 f'<animate attributeName="opacity" values="1;0.35;1" dur="{2.0 + idx * 0.5:.1f}s" repeatCount="indefinite"/></circle>')

    ecg = "M72 64 H92 L99 42 L107 84 L115 54 L121 64 H164"
    o.append(f'<path d="{ecg}" fill="none" stroke="url(#{pid}gt)" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>')
    o.append(glow_packet(ecg, dur=3.8, begin=0.0, fill="#2dd4bf", r=2.6))

    rows = (("Online · EU", "f9_s1", 20, G), ("Backup 03:00", "f9_s2", 52, C), ("Alert · SMS", "f9_s3", 84, PT))
    for text, key, yy, col in rows:
        o.append(glass_card(172, yy, 134, 24, pid, rx=12, stroke="var(--svg-stroke)"))
        o.append(f'<circle cx="187" cy="{yy + 12}" r="3.4" fill="{col}">'
                 f'<animate attributeName="opacity" values="1;0.4;1" dur="2.6s" repeatCount="indefinite"/></circle>')
        o.append(cap(199, yy + 15.5, text, key, size=9.8, fill=T2, anchor="start"))

    return s_wrap(pid, "A server with a live heartbeat and three steady states: online, backup, alert", "".join(o))


def fig_products():
    pid = "sf10_"
    o = []
    o.append(f'<circle cx="160" cy="68" r="56" fill="url(#{pid}halo)"/>')

    o.append(f'<line x1="28" y1="68" x2="292" y2="68" stroke="{L2}" stroke-width="2" stroke-linecap="round"/>')
    o.append(f'<path d="M28 68 H292" stroke="url(#{pid}gt)" stroke-width="2" stroke-opacity="0.45" stroke-dasharray="4 4"/>')
    o.append(glow_packet("M28 68 H292", dur=6.4, begin=0.0, fill="#38bdf8", r=2.9, key_times="0;0.06;0.90;0.96;1"))

    stops = ((64, "1–5 d", None, "Scope", "f10_s1", C), (160, "2–6 wk", "f10_w2", "Build", "f10_s2", PT), (256, "ship", "f10_w3", "Yours", "f10_s3", G))
    for i, (x, when, wkey, what, key, col) in enumerate(stops):
        o.append(glass_card(x - 29, 22, 58, 22, pid, rx=11, stroke="var(--svg-stroke)"))
        o.append(cap(x, 36.5, when, key=wkey, size=9.5, fill=col, cls="m", weight="600"))
        o.append(f'<line x1="{x}" y1="44" x2="{x}" y2="56" stroke="{col}" stroke-opacity="0.4" stroke-width="1"/>')
        o.append(f'<circle cx="{x}" cy="68" r="10" fill="url(#{pid}card)" stroke="{col}" stroke-width="1.6"/>')
        t1 = 0.14 + i * 0.28
        t2 = t1 + 0.06
        o.append(f'<circle cx="{x}" cy="68" r="5.2" fill="{col}">'
                 f'<animate attributeName="opacity" values="0.25;0.25;1;1;0.25" keyTimes="0;{t1:.2f};{t2:.2f};0.90;1" dur="6.4s" repeatCount="indefinite"/></circle>')
        o.append(cap(x, 100, what, key, size=10.2, fill=T if i == 2 else T2))

    return s_wrap(pid, "A timeline: scope in week one, build for six weeks, ship", "".join(o))


def fig_security():
    pid = "sf11_"
    o = []
    o.append(glass_card(16, 12, 288, 90, pid, rx=10, stroke="rgba(124,92,252,0.36)"))
    holes = {(1, 0): (0.14, 0.20), (4, 1): (0.30, 0.36), (7, 2): (0.46, 0.52), (10, 0): (0.62, 0.68)}
    for r_ in range(3):
        for c_ in range(12):
            x, y = 34 + c_ * 21, 25 + r_ * 23
            if (c_, r_) in holes:
                t1, t2 = holes[(c_, r_)]
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3.5" fill="rgba(251,113,133,0.16)" stroke="{W}" stroke-width="1.3" stroke-dasharray="2 2"/>')
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3.5" fill="url(#{pid}gt)">'
                         f'<animate attributeName="opacity" values="0;0;0.92;0.92;0" keyTimes="0;{t1:.2f};{t2:.2f};0.90;1" dur="6s" repeatCount="indefinite"/></rect>')
            else:
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3.5" fill="rgba(255,255,255,0.025)" stroke="{L1}" stroke-width="0.9"/>')

    o.append(f'<rect x="28" y="16" width="12" height="82" fill="url(#{pid}chalo)">'
             f'<animate attributeName="x" values="28;280;280;28" keyTimes="0;0.70;0.82;1" dur="6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.9;0.9;0;0;0.9" keyTimes="0;0.70;0.74;0.96;1" dur="6s" repeatCount="indefinite"/></rect>')
    o.append(f'<rect x="33" y="16" width="2.2" height="82" rx="1" fill="{C}">'
             f'<animate attributeName="x" values="33;285;285;33" keyTimes="0;0.70;0.82;1" dur="6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.95;0.95;0;0;0.95" keyTimes="0;0.70;0.74;0.96;1" dur="6s" repeatCount="indefinite"/></rect>')

    o.append(cap(18, 120, "Scan", "f11_s1", size=10, fill=C, anchor="start"))
    o.append(cap(302, 120, "Report", "f11_s2", size=10, fill=G, anchor="end"))

    return s_wrap(pid, "A scan sweeps a grid, finds four holes and seals them", "".join(o))


SERVICE_FIGS = {
    "A missed call is answered by the agent, which books a time in the calendar": fig_missed_call(),
    "The listing moves from position 14 up into the top three local results": fig_local(),
    "An enquiry, an automatic reply and a follow-up": fig_marketing(),
    "Three stations in a loop: order in, invoice, done": fig_workflow(),
    "A goal handed to an agent that runs it and returns the result": fig_agents(),
    "Four tools feed one AI core that answers in a single chat": fig_digital(),
    "Five raw sources funnelled into one clean table": fig_pipelines(),
    "The monthly bill drops from 18.000 to 6.200 kr": fig_cost(),
    "A server with a live heartbeat and three steady states: online, backup, alert": fig_hosting(),
    "A timeline: scope in week one, build for six weeks, ship": fig_products(),
    "A scan sweeps a grid, finds four holes and seals them": fig_security(),
}


def validate_svgs():
    all_svgs = list(SYS_FIGS.values()) + list(SERVICE_FIGS.values())
    ids_seen = set()
    for svg_str in all_svgs:
        assert "--accent-2" not in svg_str, "Undefined --accent-2 found!"
        for kt in re.findall(r'keyTimes="([^"]+)"', svg_str):
            nums = [float(x) for x in kt.split(";")]
            assert nums[0] == 0.0 and nums[-1] == 1.0, f"Bad endpoints in keyTimes: {kt}"
            for a, b in zip(nums, nums[1:]):
                assert a <= b and 0.0 <= a <= 1.0 and 0.0 <= b <= 1.0, f"Non-monotonic keyTimes: {kt}"
        for gid in re.findall(r'id="([^"]+)"', svg_str):
            assert gid not in ids_seen, f"Duplicate SVG id: {gid}"
            ids_seen.add(gid)
    print(f"SVG_VALIDATION_OK ({len(all_svgs)} figures, {len(ids_seen)} unique IDs)")


def inject_all():
    validate_svgs()

    # 1. Inject 4 tab figures into index.html
    ix_path = os.path.join(ROOT, "index.html")
    h = open(ix_path, encoding="utf-8").read()
    for key, fig_svg in SYS_FIGS.items():
        start = h.index(f'data-sys-panel="{key}"')
        end = h.index("</div>\n", h.index("sys__foot", start))
        seg = h[start:end]
        seg2 = re.sub(r'<div class="sys__fig">.*?</div>', f'<div class="sys__fig">{fig_svg}</div>', seg, count=1, flags=re.S)
        assert seg2 != seg or fig_svg in seg, f"Failed to replace sys__fig for {key}"
        h = h[:start] + seg2 + h[end:]
    open(ix_path, "w", encoding="utf-8").write(h)
    print("index.html: 4 tab figures injected")

    # 2. Inject 11 service figures into index.html & services.html
    svg_re = re.compile(r"<svg[^>]*>.*?</svg>", re.S)
    for page in ("index.html", "services.html"):
        p = os.path.join(ROOT, page)
        html = open(p, encoding="utf-8").read()
        replaced = [0]

        def repl(m):
            old = m.group(0)
            am = re.search(r'aria-label="([^"]+)"', old)
            if am and am.group(1) in SERVICE_FIGS:
                replaced[0] += 1
                return SERVICE_FIGS[am.group(1)]
            return old

        new_html = svg_re.sub(repl, html)
        assert replaced[0] == 11, f"{page}: expected 11 replacements, got {replaced[0]}"
        open(p, "w", encoding="utf-8").write(new_html)
        print(f"{page}: {replaced[0]} service figures injected")


if __name__ == "__main__":
    inject_all()
