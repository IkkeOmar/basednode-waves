#!/usr/bin/env python3
"""Upscale the Hero shared-stack figure (fig--reuse) and the three § 02 business
figures (fig--calls, fig--week, fig--cost) on index.html to match the cosmic
glass visual language of the 15 upscaled tab and service figures.

Preserves every data-i18n key verbatim, uses strictly monotonic SMIL keyTimes,
opacity="0" on delayed animateMotion particles (zero (0,0) startup artifacts),
and unique <defs> IDs per figure.
"""
import math
import os
import re

ROOT = "/home/omar/2026-12-20/basednode-waves"

P = "var(--accent)"        # #7c5cfc violet
PT = "var(--accent-text)"  # #a890ff light violet
C = "var(--ok)"            # #38bdf8 cyan
G = "var(--c-g4)"          # #2dd4bf teal/emerald
W = "#fb7185"              # coral (problem/before accent)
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


def glow_packet(path_d, dur=5.0, begin=0.0, fill="#38bdf8", r=2.6, key_times="0;0.08;0.88;0.96;1"):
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


def glass_card(x, y, w, h, pid, rx=10, stroke="rgba(233,236,245,0.16)", sw=1.1):
    rim = "" if rx >= h / 2 else f'<line x1="{x + rx}" y1="{y + 0.7}" x2="{x + w - rx}" y2="{y + 0.7}" stroke="rgba(255,255,255,0.22)" stroke-width="0.9" stroke-linecap="round"/>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{pid}card)" stroke="{stroke}" stroke-width="{sw}"/>' + rim


def base_defs(pid):
    return (
        f'<defs>'
        f'<linearGradient id="{pid}g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#7c5cfc"/><stop offset="1" stop-color="#38bdf8"/>'
        f'</linearGradient>'
        f'<linearGradient id="{pid}gt" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="#2dd4bf"/>'
        f'</linearGradient>'
        f'<linearGradient id="{pid}card" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#1b2144" stop-opacity="0.92"/>'
        f'<stop offset="1" stop-color="#0f1329" stop-opacity="0.92"/>'
        f'</linearGradient>'
        f'<linearGradient id="{pid}wfill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fb7185" stop-opacity="0.24"/>'
        f'<stop offset="1" stop-color="#fb7185" stop-opacity="0.01"/>'
        f'</linearGradient>'
        f'<linearGradient id="{pid}gfill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#2dd4bf" stop-opacity="0.22"/>'
        f'<stop offset="1" stop-color="#2dd4bf" stop-opacity="0.01"/>'
        f'</linearGradient>'
        f'<radialGradient id="{pid}halo" cx="0.5" cy="0.5" r="0.5">'
        f'<stop offset="0" stop-color="#7c5cfc" stop-opacity="0.38"/>'
        f'<stop offset="0.55" stop-color="#38bdf8" stop-opacity="0.12"/>'
        f'<stop offset="1" stop-color="#0b0d17" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<pattern id="{pid}hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="7" stroke="#fb7185" stroke-opacity="0.32" stroke-width="2"/>'
        f'</pattern>'
        f'</defs>'
    )


# =============================================================================
# HERO FIGURE: Shared Stack Orbital Network (fig--reuse, 460x344)
# =============================================================================
def build_hero_reuse():
    pid = "hr0_"
    o = []
    cx, cy = 230, 174

    # Deep ambient nebula glow + 3 tilted subtle orbital rings
    o.append(f'<circle cx="{cx}" cy="{cy}" r="118" fill="url(#{pid}halo)"/>')
    for rot in (0, 60, 120):
        o.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="126" ry="44" fill="none" '
            f'stroke="url(#{pid}g)" stroke-opacity="0.20" stroke-width="1" '
            f'stroke-dasharray="3 5" transform="rotate({rot} {cx} {cy})"/>'
        )

    # 6 company cards placed cleanly around the hub (wide enough for Danish labels)
    # (id, card_x, card_y, card_w, card_h, anchor_x, anchor_y, title_key, title_en, sub_key, sub_en, accent_col, is_origin)
    nodes = [
        ("co1",  16,  52, 118, 42, 134,  76, "fig_co1", "Trades / VVS", "fig_co1_s", "Built once here", PT, True),
        ("co2", 326,  52, 118, 42, 326,  76, "fig_co2", "Clinic",       "fig_co2_s", "Booking + SMS",   C,  False),
        ("co3", 336, 154, 114, 42, 336, 175, "fig_co3", "Studio",       "fig_co3_s", "Booking + Ads",   C,  False),
        ("co4", 316, 260, 128, 42, 316, 276, "fig_co4", "Webshop",      "fig_co4_s", "Auto-updated",    G,  False),
        ("co5",  16, 260, 128, 42, 144, 276, "fig_co5", "R&amp;D Lab",  "fig_co5_s", "Auto-updated",    G,  False),
        ("co6",  10, 154, 118, 42, 128, 175, "fig_co6", "Agency",       "fig_co6_s", "Auto-updated",    G,  False),
    ]

    # Connection traces from hub perimeter to each card anchor
    # Origin (Trades/VVS) flows IN to hub; other 5 fan OUT from hub
    in_path = "M134 78 C168 94, 192 126, 208 148"
    o.append(f'<path d="{in_path}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.72" stroke-width="1.7"/>')
    o.append(glow_packet(in_path, dur=6.0, begin=0.0, fill="#a890ff", r=3.0, key_times="0;0.06;0.34;0.40;1"))

    out_paths = [
        ("M252 148 C268 126, 292 94, 326 78", 2.0, "#38bdf8"),
        ("M264 174 C288 174, 312 175, 336 175", 2.2, "#38bdf8"),
        ("M252 200 C268 224, 288 256, 316 276", 2.4, "#2dd4bf"),
        ("M208 200 C192 224, 172 256, 144 276", 2.6, "#2dd4bf"),
        ("M196 174 C172 174, 150 175, 128 175", 2.8, "#2dd4bf"),
    ]
    for d, beg, col in out_paths:
        o.append(f'<path d="{d}" fill="none" stroke="url(#{pid}g)" stroke-opacity="0.34" stroke-width="1.3" stroke-dasharray="3 4"/>')
        o.append(glow_packet(d, dur=6.0, begin=beg, fill=col, r=2.6, key_times="0;0.08;0.45;0.54;1"))

    # Optional Peer Link between Clinic (top-right) & Studio (mid-right)
    peer_d = "M398 94 C412 114, 412 134, 398 154"
    o.append(f'<path d="{peer_d}" fill="none" stroke="{C}" stroke-opacity="0.75" stroke-width="1.5" stroke-dasharray="4 3"/>')
    o.append(glow_packet(peer_d, dur=3.8, begin=0.5, fill="#38bdf8", r=2.4))
    # Peer link pill cleanly tucked left-center of the curve? Better: right above Studio/below Clinic at x=292..444 y=113..134
    o.append(glass_card(292, 113, 154, 22, pid, rx=11, stroke="rgba(56,189,248,0.58)", sw=1.1))
    o.append(f'<circle cx="305" cy="124" r="2.8" fill="{C}"><animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="373" y="127.4" font-size="8.6" font-weight="600" text-anchor="middle" fill="{C}" data-i18n="fig_peer_tag">Peer link · no conflict</text>')

    # Floating "+ New upgrade" pill cleanly centered above Trades/VVS card
    o.append(glass_card(16, 16, 118, 22, pid, rx=11, stroke="rgba(168,144,255,0.68)", sw=1.1))
    o.append(f'<circle cx="29" cy="27" r="2.8" fill="{PT}"><animate attributeName="r" values="2.4;3.6;2.4" dur="2.2s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="79" y="30.4" font-size="8.6" font-weight="600" text-anchor="middle" fill="{T}" data-i18n="fig_new_feat">+ New upgrade</text>')
    o.append(f'<line x1="75" y1="38" x2="75" y2="52" stroke="{PT}" stroke-opacity="0.55" stroke-width="1.2"/>')

    # Draw the 6 glass company cards
    for _, x, y, w, h, ax, ay, tk, ten, sk, sen, col, is_orig in nodes:
        st = "rgba(168,144,255,0.58)" if is_orig else ("rgba(56,189,248,0.40)" if col == C else "rgba(45,212,191,0.34)")
        o.append(glass_card(x, y, w, h, pid, rx=10, stroke=st, sw=1.2 if is_orig else 1.0))
        # Status dot inside card left
        o.append(f'<circle cx="{x + 13}" cy="{y + 16}" r="3.4" fill="{col}"/>')
        o.append(f'<text x="{x + 23}" y="{y + 19}" font-size="9.6" font-weight="600" fill="{T}" data-i18n="{tk}">{ten}</text>')
        o.append(f'<text x="{x + 23}" y="{y + 32.5}" font-size="8.0" fill="{T3}" data-i18n="{sk}">{sen}</text>')
        # Connection pin on edge facing hub
        o.append(f'<circle cx="{ax}" cy="{ay}" r="3.2" fill="#0b0d17" stroke="{col}" stroke-width="1.4"/>')

    # Central BasedNode Hub (luminous cosmic hexagon + breathing ripple ring)
    o.append(f'<circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="{P}" stroke-width="1.2">'
             f'<animate attributeName="r" values="36;54" dur="6s" begin="1.8s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.65;0" dur="6s" begin="1.8s" repeatCount="indefinite"/></circle>')
    o.append(f'<polygon points="{hex_pts(cx, cy, 40)}" fill="url(#{pid}card)" stroke="url(#{pid}g)" stroke-width="1.8"/>')
    o.append(f'<polygon points="{hex_pts(cx, cy, 34)}" fill="rgba(124,92,252,0.22)" stroke="none"/>')
    o.append(f'<text x="{cx}" y="{cy - 1}" font-size="8.8" font-weight="700" letter-spacing="1.2" text-anchor="middle" fill="{T}" class="m">BASEDNODE</text>')
    o.append(f'<text x="{cx}" y="{cy + 12}" font-size="6.8" letter-spacing="1.0" text-anchor="middle" fill="{C}" class="m" data-i18n="fig_hub_sub">SHARED STACK</text>')

    return (
        f'<svg class="fig__art fig__art--reuse" viewBox="0 0 460 320" role="img" aria-labelledby="figReuseTitle">'
        f'<title id="figReuseTitle" data-i18n="fig_r_alt">BasedNode sits at the centre on one shared stack: an upgrade built for one business ripples out to every other company, and non-competing businesses can optionally link their systems directly. The stack is only shared when a customer agrees to it, in exchange for a lower price, and the system still runs on that customer\'s own machine.</title>'
        + base_defs(pid)
        + "".join(o)
        + '</svg>'
    )


# =============================================================================
# § 02 CARD 1: Trades & local services (fig--calls, 300x116)
# =============================================================================
def build_who_calls():
    pid = "w01_"
    o = []
    o.append(glass_card(2, 2, 296, 112, pid, rx=12, stroke="rgba(233,236,245,0.14)"))
    o.append(f'<line x1="14" y1="58" x2="286" y2="58" stroke="{L1}" stroke-width="0.9"/>')

    # Row 1: Before (7 calls: 4 answered, 3 missed)
    o.append(f'<text x="14" y="34.5" font-size="9.2" font-weight="600" fill="{T3}" class="m" data-i18n="fig_a_before">Before</text>')
    o.append(f'<line x1="60" y1="31" x2="188" y2="31" stroke="{L2}" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="2 3"/>')
    missed_idx = {1, 3, 5}
    for i in range(7):
        cx_ = 64 + i * 20
        if i in missed_idx:
            o.append(f'<circle cx="{cx_}" cy="31" r="6.8" fill="rgba(251,113,133,0.14)" stroke="{W}" stroke-width="1.3"/>')
            o.append(f'<path d="M{cx_-2.4} 28.6l4.8 4.8M{cx_+2.4} 28.6l-4.8 4.8" stroke="{W}" stroke-width="1.3" stroke-linecap="round"/>')
        else:
            o.append(f'<circle cx="{cx_}" cy="31" r="6.2" fill="rgba(56,189,248,0.14)" stroke="{C}" stroke-opacity="0.65" stroke-width="1.1"/>')
            o.append(f'<circle cx="{cx_}" cy="31" r="2.2" fill="{C}" fill-opacity="0.8"/>')
    # Right badge: 3 missed
    o.append(f'<rect x="198" y="20" width="90" height="22" rx="11" fill="rgba(251,113,133,0.14)" stroke="rgba(251,113,133,0.48)" stroke-width="1"/>')
    o.append(f'<text x="243" y="34" font-size="8.6" font-weight="600" text-anchor="middle" fill="{W}" class="m" data-i18n="fig_a_out1">3 missed</text>')

    # Row 2: After (all 7 calls answered with glowing sweep)
    o.append(f'<text x="14" y="88.5" font-size="9.2" font-weight="600" fill="{G}" class="m" data-i18n="fig_a_after">After</text>')
    o.append(f'<line x1="60" y1="85" x2="188" y2="85" stroke="url(#{pid}gt)" stroke-opacity="0.55" stroke-width="1.5"/>')
    o.append(glow_packet("M60 85 H188", dur=4.5, begin=0.0, fill="#2dd4bf", r=2.4))
    for i in range(7):
        cx_ = 64 + i * 20
        t1 = round(0.08 + i * 0.10, 2)
        t2 = round(t1 + 0.06, 2)
        o.append(f'<circle cx="{cx_}" cy="85" r="6.8" fill="rgba(45,212,191,0.18)" stroke="{G}" stroke-width="1.3">'
                 f'<animate attributeName="opacity" values="0.55;0.55;1;1;0.55" keyTimes="0;{t1:.2f};{t2:.2f};0.90;1" dur="4.5s" repeatCount="indefinite"/></circle>')
        o.append(f'<path d="M{cx_-2.8} 85.2l2 2 4-4.2" fill="none" stroke="{G}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    # Right badge: none missed
    o.append(f'<rect x="198" y="74" width="90" height="22" rx="11" fill="rgba(45,212,191,0.16)" stroke="rgba(45,212,191,0.55)" stroke-width="1"/>')
    o.append(f'<text x="243" y="88" font-size="8.4" font-weight="600" text-anchor="middle" fill="{G}" class="m" data-i18n="fig_a_out2">none missed</text>')

    return (
        f'<figure class="fig fig--calls">'
        f'<svg class="fig__art" viewBox="0 0 300 116" aria-hidden="true" focusable="false">'
        + base_defs(pid)
        + "".join(o)
        + '</svg>'
        f'<p class="sr-only" data-i18n="fig_a_alt">Two rows of seven calls: in the first, three are missed; in the second, every call is answered.</p>'
        f'</figure>'
    )


# =============================================================================
# § 02 CARD 2: Small teams (fig--week, 300x116)
# =============================================================================
def build_who_week():
    pid = "w02_"
    o = []
    o.append(glass_card(2, 2, 296, 112, pid, rx=12, stroke="rgba(233,236,245,0.14)"))
    o.append(f'<line x1="14" y1="58" x2="286" y2="58" stroke="{L1}" stroke-width="0.9"/>')

    # Subtle vertical dashed guide showing repetitive work collapsing left (x=196 -> x=104)
    o.append(f'<path d="M196 44 C196 58, 104 58, 104 72" fill="none" stroke="url(#{pid}gt)" stroke-opacity="0.48" stroke-width="1.2" stroke-dasharray="3 3"/>')

    # Row 1: Before (62% repetitive drag | 38% your work)
    o.append(f'<text x="14" y="34.5" font-size="9.2" font-weight="600" fill="{T3}" class="m" data-i18n="fig_b_before">Before</text>')
    # Repetitive work bar
    o.append(f'<rect x="52" y="18" width="144" height="26" rx="6" fill="rgba(251,113,133,0.10)" stroke="rgba(251,113,133,0.48)" stroke-width="1.1"/>')
    o.append(f'<rect x="52" y="18" width="144" height="26" rx="6" fill="url(#{pid}hatch)"/>')
    o.append(f'<text x="124" y="34.2" font-size="8.8" font-weight="600" text-anchor="middle" fill="{W}" data-i18n="fig_b_repetitive">repetitive work</text>')
    # Cramped your work bar
    o.append(f'<rect x="200" y="18" width="86" height="26" rx="6" fill="rgba(124,92,252,0.18)" stroke="rgba(168,144,255,0.42)" stroke-width="1.1"/>')
    o.append(f'<text x="243" y="34.2" font-size="8.8" font-weight="500" text-anchor="middle" fill="{T2}" data-i18n="fig_b_yours">your work</text>')

    # Row 2: After (22% AI system | 78% your work)
    o.append(f'<text x="14" y="88.5" font-size="9.2" font-weight="600" fill="{G}" class="m" data-i18n="fig_b_after">After</text>')
    # Compact AI system pill
    o.append(f'<rect x="52" y="72" width="52" height="26" rx="6" fill="rgba(124,92,252,0.24)" stroke="{P}" stroke-width="1.2"/>')
    o.append(f'<text x="78" y="88.2" font-size="8.8" font-weight="600" text-anchor="middle" fill="{PT}" data-i18n="fig_b_system">system</text>')
    # Expanded glowing your work bar
    o.append(f'<rect x="108" y="72" width="178" height="26" rx="6" fill="url(#{pid}gt)" fill-opacity="0.24" stroke="{G}" stroke-width="1.3"/>')
    o.append(f'<text x="197" y="88.2" font-size="9.4" font-weight="600" text-anchor="middle" fill="{T}" data-i18n="fig_b_yours">your work</text>')
    o.append(glow_packet("M112 97 H282", dur=4.4, begin=0.2, fill="#2dd4bf", r=2.0))

    return (
        f'<figure class="fig fig--week">'
        f'<svg class="fig__art" viewBox="0 0 300 116" aria-hidden="true" focusable="false">'
        + base_defs(pid)
        + "".join(o)
        + '</svg>'
        f'<p class="sr-only" data-i18n="fig_b_alt">Two bars of equal length show the same week of work before and after: the repetitive part shrinks to a short system segment, and your own work fills the rest.</p>'
        f'</figure>'
    )


# =============================================================================
# § 02 CARD 3: Companies already using AI (fig--cost, 300x116)
# =============================================================================
def build_who_cost():
    pid = "w03_"
    o = []
    o.append(glass_card(2, 2, 296, 112, pid, rx=12, stroke="rgba(233,236,245,0.14)"))

    # Subtle chart gridlines + axes
    for gy in (28, 52, 76):
        o.append(f'<line x1="28" y1="{gy}" x2="282" y2="{gy}" stroke="{L1}" stroke-opacity="0.38" stroke-width="0.8"/>')
    o.append(f'<path d="M28 16 V96 H282" fill="none" stroke="{L2}" stroke-width="1.1" stroke-linecap="round"/>')
    o.append(f'<text x="34" y="22" font-size="8.0" fill="{T3}" class="m" data-i18n="fig_c_cost">cost</text>')
    o.append(f'<text x="282" y="107" font-size="8.0" text-anchor="end" fill="{T3}" class="m" data-i18n="fig_c_time">time</text>')

    # Climbing Closed Subscriptions curve + area
    closed_line = "M28 96 C88 86, 146 66, 200 44 C228 32, 250 24, 272 20"
    closed_area = closed_line + " L272 96 L28 96 Z"
    o.append(f'<path d="{closed_area}" fill="url(#{pid}wfill)"/>')
    o.append(f'<path d="{closed_line}" fill="none" stroke="{W}" stroke-width="2" stroke-linecap="round"/>')
    o.append(f'<circle cx="272" cy="20" r="3.4" fill="{W}"><animate attributeName="r" values="3.0;4.6;3.0" dur="2.4s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="262" y="18" font-size="8.8" font-weight="600" text-anchor="end" fill="{W}" data-i18n="fig_c_closed">Closed subscriptions</text>')

    # Flat Own Setup curve + area
    open_line = "M28 96 C88 92, 160 88, 272 84"
    open_area = open_line + " L272 96 L28 96 Z"
    o.append(f'<path d="{open_area}" fill="url(#{pid}gfill)"/>')
    o.append(f'<path d="{open_line}" fill="none" stroke="url(#{pid}gt)" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(glow_packet(open_line, dur=4.8, begin=0.0, fill="#2dd4bf", r=2.4))
    o.append(f'<circle cx="272" cy="84" r="3.2" fill="{G}"/>')
    o.append(f'<text x="262" y="75" font-size="8.8" font-weight="600" text-anchor="end" fill="{G}" data-i18n="fig_c_open">Your own setup</text>')

    # Vertical savings gap indicator on right
    o.append(f'<line x1="272" y1="28" x2="272" y2="76" stroke="{G}" stroke-opacity="0.45" stroke-width="1.1" stroke-dasharray="2 3"/>')
    o.append(f'<circle cx="28" cy="96" r="2.8" fill="{T2}"/>')

    return (
        f'<figure class="fig fig--cost">'
        f'<svg class="fig__art" viewBox="0 0 300 116" aria-hidden="true" focusable="false">'
        + base_defs(pid)
        + "".join(o)
        + '</svg>'
        f'<p class="sr-only" data-i18n="fig_c_alt">A chart of cost over time: two curves start at the same point. One climbs steeply for closed subscriptions, the other stays almost flat for your own setup.</p>'
        f'</figure>'
    )


def validate(svgs):
    ids_seen = set()
    for s in svgs:
        assert "--accent-2" not in s, "Undefined --accent-2 found!"
        for kt in re.findall(r'keyTimes="([^"]+)"', s):
            nums = [float(x) for x in kt.split(";")]
            assert nums[0] == 0.0 and nums[-1] == 1.0, f"Bad keyTimes endpoints: {kt}"
            for a, b in zip(nums, nums[1:]):
                assert a <= b and 0.0 <= a <= 1.0 and 0.0 <= b <= 1.0, f"Non-monotonic keyTimes: {kt}"
        for gid in re.findall(r'id="([^"]+)"', s):
            if gid == "figReuseTitle":
                continue
            assert gid not in ids_seen, f"Duplicate id: {gid}"
            ids_seen.add(gid)
    print(f"TOP_FIGS_VALIDATION_OK ({len(svgs)} figures, {len(ids_seen)} unique IDs)")


def inject():
    hero_svg = build_hero_reuse()
    who_calls = build_who_calls()
    who_week = build_who_week()
    who_cost = build_who_cost()
    validate([hero_svg, who_calls, who_week, who_cost])

    p = os.path.join(ROOT, "index.html")
    h = open(p, encoding="utf-8").read()

    # 1. Replace hero SVG inside <figure class="fig fig--reuse"> (preserve figcaption!)
    m_hero = re.search(r'<svg class="fig__art fig__art--reuse".*?</svg>', h, re.S)
    assert m_hero, "Hero fig--reuse svg not found"
    h = h[:m_hero.start()] + hero_svg + h[m_hero.end():]

    # 2. Replace the 3 figures inside § 02 (#who)
    for cls, rep in (("fig fig--calls", who_calls), ("fig fig--week", who_week), ("fig fig--cost", who_cost)):
        m = re.search(rf'<figure class="{cls}">.*?</figure>', h, re.S)
        assert m, f"Figure {cls} not found"
        h = h[:m.start()] + rep + h[m.end():]

    open(p, "w", encoding="utf-8").write(h)
    print("index.html: hero fig--reuse + 3 § 02 figures injected")


if __name__ == "__main__":
    inject()
