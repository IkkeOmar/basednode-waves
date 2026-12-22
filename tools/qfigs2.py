"""Second pass on the service figures.

One rule set, held by every figure:

  * viewBox 320 x 128, strokes 1.2-1.5, radius 5-10
  * at most three pieces of text per figure, 10-10.5px, 1-2 words each
  * the moving dot travels ONLY through empty space - it never crosses a label
  * the label sits on one baseline (y=108) so a row of cards reads as a row
"""

P = "var(--accent)"
C = "var(--c-g2)"
B = "var(--c-g3)"
T = "var(--text)"
T2 = "var(--text-2)"
T3 = "var(--text-3)"
L1 = "var(--line)"
L2 = "var(--line-2)"
BG2 = "var(--bg-2)"
BG3 = "var(--bg-3)"


def cap(x, y, s, key=None, size=10.5, fill=T2, anchor="middle", cls=None):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    k = f' data-i18n="{key}"' if key else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{a}{c}{k}>{s}</text>'


def dot(d, dur=7.0, r=3.4, fill=P, begin=0.0, key_times="0;0.05;0.9;0.97;1"):
    return ('<circle r="%s" fill="%s">'
            '<animateMotion dur="%ss" begin="%ss" repeatCount="indefinite" path="%s"/>'
            '<animate attributeName="opacity" values="0;1;1;1;0" keyTimes="%s" '
            'dur="%ss" begin="%ss" repeatCount="indefinite"/></circle>'
            % (r, fill, dur, begin, d, key_times, dur, begin))


def rail(segs, y=68):
    out = ['<g stroke="var(--line-2)" stroke-width="1.2" stroke-dasharray="2 5">']
    for a, b in segs:
        out.append(f'<line x1="{a}" y1="{y}" x2="{b}" y2="{y}"/>')
    out.append("</g>")
    return "".join(out)


def svg(body, label):
    return ('<svg class="sfig" viewBox="0 0 320 128" role="img" aria-label="%s">%s</svg>'
            % (label, body))


# ----------------------------------------------------- 3 marketing automation
def fig_marketing():
    o = [rail([(64, 140), (180, 258)]), dot("M64 68 H258", 7)]
    # an enquiry form
    o.append('<rect x="29" y="46" width="33" height="44" rx="4" fill="var(--bg-2)" '
             'stroke="var(--text-2)" stroke-width="1.5"/>')
    for yy in (58, 66, 74):
        o.append(f'<line x1="35" y1="{yy}" x2="56" y2="{yy}" stroke="var(--line-2)" '
                 'stroke-width="1.2" stroke-linecap="round"/>')
    o.append(cap(45, 108, "Enquiry", "f3_s1"))
    # the reply, with the clock badge
    o.append('<rect x="104" y="18" width="112" height="30" rx="8" fill="var(--bg-2)" '
             'stroke="var(--line-2)" stroke-width="1"/>')
    o.append('<line x1="116" y1="28" x2="176" y2="28" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-linecap="round"/>')
    o.append('<line x1="116" y1="36" x2="156" y2="36" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-linecap="round"/>')
    o.append(cap(206, 36, "60 s", size=10.5, fill=P, anchor="end", cls="m"))
    o.append('<line x1="160" y1="48" x2="160" y2="52" stroke="var(--text-3)" stroke-width="1.2"/>')
    o.append('<circle cx="160" cy="68" r="16" fill="var(--bg-2)" stroke="var(--accent)" '
             'stroke-width="1.5"/>')
    o.append('<rect x="152" y="62" width="16" height="11" rx="4" fill="none" stroke="var(--accent)" '
             'stroke-width="1.3"/>')
    o.append(cap(160, 108, "Reply", "f3_s2"))
    # the follow-up, three days later
    o.append('<rect x="252" y="30" width="46" height="18" rx="9" fill="none" stroke="var(--line-2)" '
             'stroke-width="1"/>')
    o.append(cap(275, 43, "3 d", size=10.5, fill=P, cls="m"))
    o.append('<circle cx="275" cy="68" r="16" fill="var(--bg-2)" stroke="var(--accent)" '
             'stroke-width="1.5"/>')
    o.append('<path d="M268 68.5l4.5 4.5 9-9.5" fill="none" stroke="var(--accent)" stroke-width="1.8" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(275, 108, "Follow-up", "f3_s3"))
    return svg("".join(o), "An enquiry, an automatic reply and a follow-up")


# ------------------------------------------------------ 4 workflow automation
def fig_workflow():
    o = []
    # loop between three stations
    o.append('<g stroke="var(--line-2)" stroke-width="1.2" stroke-dasharray="2 5">'
             '<line x1="176" y1="52" x2="220" y2="88"/>'
             '<line x1="204" y1="108" x2="116" y2="108"/>'
             '<line x1="100" y1="88" x2="144" y2="52"/></g>')
    o.append(dot("M160 34 L232 96 L88 96 Z", 7))
    for cx, cy, glyph in ((160, 34, "doc"), (232, 96, "bill"), (88, 96, "check")):
        o.append(f'<rect x="{cx - 17}" y="{cy - 17}" width="34" height="34" rx="7" '
                 'fill="var(--bg-2)" stroke="var(--accent)" stroke-width="1.5"/>')
        if glyph == "doc":
            for yy in (cy - 6, cy, cy + 6):
                o.append(f'<line x1="{cx - 8}" y1="{yy}" x2="{cx + 8}" y2="{yy}" '
                         'stroke="var(--accent)" stroke-width="1.3" stroke-linecap="round"/>')
        elif glyph == "bill":
            o.append(f'<path d="M{cx - 7} {cy - 8}h14v16l-3.5 -3 -3.5 3 -3.5 -3 -3.5 3z" '
                     'fill="none" stroke="var(--accent)" stroke-width="1.3" stroke-linejoin="round"/>')
        else:
            o.append(f'<path d="M{cx - 7} {cy}l5 5 9 -10" fill="none" stroke="var(--accent)" '
                     'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(160, 14, "Order in", "f4_s1"))
    o.append(cap(232, 124, "Invoice", "f4_s2"))
    o.append(cap(88, 124, "Done", "f4_s3"))
    return svg("".join(o), "Three stations in a loop: order in, invoice, done")


# -------------------------------------------------------------- 5 AI agents
def fig_agents():
    o = []
    # the goal
    o.append('<rect x="10" y="50" width="60" height="36" rx="8" fill="var(--bg-2)" '
             'stroke="var(--line-2)" stroke-width="1"/>')
    o.append(cap(40, 72, "Goal", "f5_s1", size=11, fill=T))
    # the agent, running on its own
    o.append('<circle cx="160" cy="68" r="22" fill="var(--bg-2)" stroke="var(--accent)" '
             'stroke-width="1.5"/>')
    o.append(cap(160, 72.5, "AI", size=12, fill=T, cls="m"))
    o.append('<circle r="2.8" fill="var(--accent)">'
             '<animateMotion dur="5s" repeatCount="indefinite" '
             'path="M160 43 a25 25 0 1 1 -0.1 0 z"/>'
             '<animate attributeName="opacity" values="1;0.45;1" dur="5s" repeatCount="indefinite"/>'
             '</circle>')
    # the output
    o.append('<rect x="238" y="50" width="72" height="36" rx="8" fill="var(--bg-2)" '
             'stroke="var(--line-2)" stroke-width="1"/>')
    o.append('<circle cx="256" cy="68" r="8" fill="none" stroke="var(--accent)" stroke-width="1.5"/>')
    o.append('<path d="M252 68.5l3 3 5.5 -6" fill="none" stroke="var(--accent)" stroke-width="1.5" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(cap(272, 72, "Done", "f5_s3", size=10.5, fill=T2, anchor="start"))
    o.append('<g stroke="var(--line-2)" stroke-width="1.2" stroke-dasharray="2 5">'
             '<line x1="72" y1="68" x2="136" y2="68"/><line x1="184" y1="68" x2="236" y2="68"/></g>')
    o.append(cap(40, 106, "Ask", "f5_s4"))
    o.append(cap(160, 119, "runs on its own", "f5_s2"))
    return svg("".join(o), "A goal handed to an agent that runs it and returns the result")


# --------------------------------------------------------- 6 digital systems
def fig_digital():
    o = []
    o.append(cap(12, 12, "Connected tools", "f6_l", anchor="start"))
    o.append(cap(253, 12, "One chat", "f6_r"))
    rows = (26, 52, 78, 104)
    for i, cy in enumerate(rows):
        o.append(f'<rect x="10" y="{cy - 11}" width="72" height="22" rx="5" fill="var(--bg-2)" '
                 'stroke="var(--line-2)" stroke-width="1"/>')
        o.append(f'<circle cx="23" cy="{cy}" r="3" fill="var(--c-g2)"/>')
        o.append(f'<line x1="32" y1="{cy}" x2="72" y2="{cy}" stroke="var(--line-2)" '
                 'stroke-width="1.2" stroke-linecap="round"/>')
        o.append(f'<line x1="82" y1="{cy}" x2="132" y2="68" stroke="var(--line-2)" '
                 'stroke-width="1" stroke-dasharray="2 4"/>')
    # the single core
    o.append('<circle cx="150" cy="68" r="18" fill="var(--bg-2)" stroke="var(--accent)" '
             'stroke-width="1.5"/>')
    o.append(cap(150, 72.5, "AI", size=12, fill=T, cls="m"))
    # the answer, in the chat
    o.append('<line x1="168" y1="68" x2="194" y2="68" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-dasharray="2 4"/>')
    o.append('<rect x="196" y="26" width="114" height="84" rx="10" fill="var(--bg-2)" '
             'stroke="var(--line-2)" stroke-width="1"/>')
    o.append('<line x1="208" y1="42" x2="282" y2="42" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-linecap="round"/>')
    o.append('<line x1="208" y1="54" x2="262" y2="54" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-linecap="round"/>')
    o.append('<line x1="208" y1="66" x2="276" y2="66" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-linecap="round"/>')
    o.append('<circle cx="218" cy="86" r="7" fill="none" stroke="var(--accent)" stroke-width="1.4"/>')
    o.append('<path d="M215 86.5l2.5 2.5 4.5 -5" fill="none" stroke="var(--accent)" stroke-width="1.4" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    o.append('<line x1="232" y1="86" x2="284" y2="86" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-linecap="round"/>')
    # a request runs from a tool, through the core, into the chat
    o.append(dot("M84 68 H196", 7))
    return svg("".join(o), "Four tools feed one AI core that answers in a single chat")


# ---------------------------------------------------------- 7 data pipelines
def fig_pipelines():
    o = []
    o.append(cap(12, 12, "5 raw sources", "f7_l", anchor="start"))
    o.append(cap(308, 12, "1 clean table", "f7_r", anchor="end"))
    for i, yy in enumerate((22, 40, 58, 76, 94)):
        o.append(f'<rect x="10" y="{yy}" width="50" height="13" rx="3" fill="var(--bg-2)" '
                 'stroke="var(--line-2)" stroke-width="1"/>')
        o.append(f'<line x1="16" y1="{yy + 6.5}" x2="42" y2="{yy + 6.5}" stroke="var(--text-3)" '
                 'stroke-width="1.2" stroke-linecap="round" stroke-dasharray="3 3"/>')
        o.append(f'<path d="M60 {yy + 6.5} L104 56" fill="none" stroke="var(--line-2)" '
                 'stroke-width="1" stroke-dasharray="2 4"/>')
    # the funnel
    o.append('<path d="M110 42 H140 L131 66 V96 H123 V66 Z" fill="none" stroke="var(--text-2)" '
             'stroke-width="1.4" stroke-linejoin="round"/>')
    o.append('<line x1="148" y1="72" x2="170" y2="72" stroke="var(--line-2)" stroke-width="1.2" '
             'stroke-dasharray="2 4"/>')
    # the clean table
    for r_ in range(4):
        for c_ in range(7):
            x, y = 178 + c_ * 19, 34 + r_ * 17
            fill = "var(--accent)" if (r_, c_) in {(0, 0), (0, 3), (1, 1), (2, 4), (3, 2)} else "none"
            o.append(f'<rect x="{x}" y="{y}" width="15" height="12" rx="2" fill="{fill}" '
                     'fill-opacity="0.85" stroke="var(--line-2)" stroke-width="1"/>')
    o.append(dot("M60 66 L112 66", 4.2, 2.8, C))
    return svg("".join(o), "Five raw sources funnelled into one clean table")


# -------------------------------------------------------------- 8 lower bill
def fig_cost():
    o = []
    o.append('<line x1="40" y1="104" x2="296" y2="104" stroke="var(--line-2)" stroke-width="1.2"/>')
    # before: the tall bar
    o.append('<rect x="64" y="28" width="48" height="76" rx="5" fill="var(--bg-3)" '
             'stroke="var(--line-2)" stroke-width="1.2"/>')
    o.append(cap(88, 22, "18.000 kr", size=10.5, fill=T3, cls="m"))
    o.append(cap(88, 121, "Before", "f8_b"))
    # after: the short bar
    o.append('<rect x="176" y="72" width="48" height="32" rx="5" fill="var(--accent)" '
             'fill-opacity="0.9" stroke="var(--accent)" stroke-width="1.2"/>')
    o.append(cap(200, 66, "6.200 kr", size=10.5, fill=P, cls="m"))
    o.append(cap(200, 121, "After", "f8_a"))
    # the drop
    o.append('<path d="M118 40 L168 68" fill="none" stroke="var(--accent)" stroke-width="1.4" '
             'stroke-dasharray="3 4"/>')
    o.append('<path d="M162 70l9 1-4-8" fill="none" stroke="var(--accent)" stroke-width="1.4" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    o.append('<rect x="234" y="38" width="56" height="22" rx="11" fill="var(--accent)" '
             'fill-opacity="0.16" stroke="var(--accent)" stroke-width="1"/>')
    o.append(cap(262, 53, "−65%", size=11, fill=P, cls="m"))
    o.append(dot("M118 40 L168 68", 4.6, 2.8, P))
    return svg("".join(o), "The monthly bill drops from 18.000 to 6.200 kr")


# ------------------------------------------------------- 9 hosting monitoring
def fig_hosting():
    o = []
    # the server
    o.append('<rect x="18" y="34" width="46" height="60" rx="6" fill="var(--bg-2)" '
             'stroke="var(--text-2)" stroke-width="1.5"/>')
    for yy in (50, 64, 78):
        o.append(f'<line x1="27" y1="{yy}" x2="55" y2="{yy}" stroke="var(--line-2)" '
                 'stroke-width="1.2" stroke-linecap="round"/>')
        o.append(f'<circle cx="50" cy="{yy - 6}" r="1.6" fill="var(--c-g2)"/>')
    # the heartbeat
    o.append('<path d="M72 64 H96 L103 46 L111 82 L118 64 H162" fill="none" stroke="var(--accent)" '
             'stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/>')
    # three steady states
    labels = (("Online · EU", "f9_s1", 26), ("Backup 03:00", "f9_s2", 52), ("Alert · SMS", "f9_s3", 78))
    for text, key, yy in labels:
        o.append(f'<rect x="176" y="{yy}" width="132" height="21" rx="10" fill="var(--bg-2)" '
                 'stroke="var(--line-2)" stroke-width="1"/>')
        o.append(f'<circle cx="190" cy="{yy + 10.5}" r="3.2" fill="var(--c-g2)"/>')
        o.append(cap(200, yy + 14, text, key, anchor="start"))
    o.append(dot("M72 64 H162", 4.4, 2.8, C))
    return svg("".join(o), "A server with a live heartbeat and three steady states: online, "
                           "backup, alert")


# --------------------------------------------------------- 10 custom products
def fig_products():
    o = []
    o.append('<line x1="26" y1="70" x2="296" y2="70" stroke="var(--line-2)" stroke-width="1.2"/>')
    stops = ((66, "1–5 d", "Scope", "f10_s1"), (160, "2–6 wk", "Build", "f10_s2"),
             (258, "ship", "Yours", "f10_s3"))
    for i, (x, when, what, key) in enumerate(stops):
        o.append(f'<circle cx="{x}" cy="70" r="7" fill="var(--bg-2)" stroke="var(--accent)" '
                 'stroke-width="1.5"/>')
        o.append(cap(x, 54, when, size=10.5, fill=P, cls="m"))
        o.append(cap(x, 96, what, key))
    # the build walks the timeline
    o.append(dot("M26 70 H296", 7, 3.4, P, key_times="0;0.05;0.9;0.97;1"))
    for i, (x, _, _, _) in enumerate(stops):
        o.append(f'<circle cx="{x}" cy="70" r="7" fill="var(--accent)">'
                 f'<animate attributeName="opacity" values="0;0;1;1;0" '
                 f'keyTimes="0;{0.12 + i * 0.26:.2f};{0.16 + i * 0.26:.2f};0.9;1" '
                 'dur="7s" repeatCount="indefinite"/></circle>')
    return svg("".join(o), "A timeline: scope in week one, build for six weeks, ship")


# ----------------------------------------------------------- 11 security test
def fig_security():
    o = []
    o.append('<rect x="16" y="16" width="288" height="88" rx="9" fill="var(--bg-2)" '
             'stroke="var(--line-2)" stroke-width="1"/>')
    holes = {(1, 0), (4, 1), (7, 2), (10, 0)}
    for r_ in range(3):
        for c_ in range(12):
            x, y = 34 + c_ * 21, 30 + r_ * 22
            if (c_, r_) in holes:
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="none" '
                         'stroke="var(--accent)" stroke-width="1.3" stroke-dasharray="2 2"/>')
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="var(--accent)">'
                         f'<animate attributeName="opacity" values="0;0;0.85;0.85;0" '
                         f'keyTimes="0;{0.25 + c_ * 0.08:.2f};{0.33 + c_ * 0.08:.2f};0.9;1" '
                         'dur="6s" repeatCount="indefinite"/></rect>')
            else:
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="none" '
                         'stroke="var(--line-2)" stroke-width="1"/>')
    # the scan sweeps the surface
    o.append('<rect x="30" y="18" width="2" height="84" fill="var(--c-g2)" fill-opacity="0.8">'
             '<animate attributeName="x" values="30;284;284;30" keyTimes="0;0.5;0.55;1" '
             'dur="6s" repeatCount="indefinite"/>'
             '<animate attributeName="opacity" values="0.85;0.85;0;0;0.85" '
             'keyTimes="0;0.5;0.52;0.98;1" dur="6s" repeatCount="indefinite"/></rect>')
    o.append(cap(16, 124, "Scan", "f11_s1", anchor="start"))
    o.append(cap(304, 124, "Report", "f11_s2", anchor="end"))
    return svg("".join(o), "A scan sweeps a grid, finds four holes and seals them")


FIGS = {
    "marketing": fig_marketing,
    "workflow": fig_workflow,
    "agents": fig_agents,
    "digital": fig_digital,
    "pipelines": fig_pipelines,
    "cost": fig_cost,
    "hosting": fig_hosting,
    "products": fig_products,
    "security": fig_security,
}
