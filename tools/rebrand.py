"""Apply the quantum/nano rebrand to the four pages.

Every <svg> in the pages is classified by its class and content; the ones that
carry artwork are redrawn, the rest (flags, the theme toggle, the FAQ
affordance, the real tool logos on the about page) are left alone.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qbrand  # noqa: E402
import qfigs  # noqa: E402

BASE = os.path.dirname(HERE)
PAGES = ("index.html", "services.html", "about.html", "contact.html")

FIG_KEYS = {
    "f_mc_t1": "v3_missed-call", "f_loc_b": "v3_local", "f_mkt_b": "v3_marketing",
    "f_wf_b": "v3_workflow", "f_ag_c1": "v3_agents", "f_dig_b": "v3_digital",
    "f_pip_b": "v3_pipelines", "f_cst_t": "v3_cost", "f_hst_b": "v3_hosting",
    "f_prd_t1": "v3_products", "f_sec_b": "v3_security",
}
GLYPHS = ("slit", "couple", "well", "defect", "spectrum")
CARD_ICONS = ("hex", "flow", "atom")
ICO_ICONS = ("packet", "packet", "peak", "flow", "lattice", "levels", "dot", "orbital", "gate")

SVG_RE = re.compile(r"<svg\b.*?</svg>", re.S)
TEXT_RE = re.compile(r"<text\b.*?</text>", re.S)


def texts_of(svg):
    return TEXT_RE.findall(svg)


def keyed(svg):
    out = {}
    for tag in texts_of(svg):
        m = re.search(r'data-i18n="([^"]+)"', tag)
        if m:
            out[m.group(1)] = tag
    return out


def hero_texts(svg):
    out = keyed(svg)
    for tag in texts_of(svg):
        if "data-i18n=" not in tag.split(">", 1)[0] and "fig__hublabel" in tag:
            out["__hub"] = tag
    return out


def figure_key(svg):
    for probe, name in FIG_KEYS.items():
        if f'data-i18n="{probe}"' in svg:
            return name
    return None


def rebrand_svg(svg, counters):
    head = svg.split(">", 1)[0]
    cls = re.search(r'class="([^"]+)"', head)
    cls = cls.group(1) if cls else ""
    vb = re.search(r'viewBox="([^"]+)"', head)
    vb = vb.group(1) if vb else ""

    if "logo__mark" in cls:
        return qbrand.mark()
    if "ph__hammer" in cls:
        return qbrand.icon("probe", cls="ph__hammer")
    if cls == "sfig":
        key = figure_key(svg)
        if key:
            return qfigs.FIGS[key](qfigs.Texts(texts_of(svg)))
        return svg
    if "fig__art--reuse" in cls:
        return qbrand.hero(svg, hero_texts(svg))
    if cls == "fig__art":
        if vb == "0 0 216 28":
            return qbrand.strip_calls("before" if "fig__slot--off" in svg else "after")
        if vb == "0 0 240 30":
            defs = re.search(r"<defs>.*?</defs>", svg, re.S)
            new = qbrand.strip_week("before" if "wk-seg--hatch" in svg else "after", texts_of(svg))
            if defs:
                new = new.replace(">", ">" + defs.group(0), 1)
            return new
        if vb == "0 0 240 104":
            return qbrand.strip_cost(texts_of(svg))
        return svg
    if "sec__glyph" in cls:
        i = counters.setdefault("glyph", 0)
        counters["glyph"] += 1
        return qbrand.sec_glyph(GLYPHS[i % len(GLYPHS)], vb or "0 0 32 24")
    if "card__icon" in cls:
        i = counters.setdefault("card", 0)
        counters["card"] += 1
        return qbrand.icon(CARD_ICONS[i % len(CARD_ICONS)], cls="card__icon")
    if cls == "ico":
        i = counters.setdefault("ico", 0)
        counters["ico"] += 1
        return qbrand.icon(ICO_ICONS[i % len(ICO_ICONS)], cls="ico")
    return svg


def rebrand_page(path):
    html = open(path, encoding="utf-8").read()
    counters = {}
    out, last = [], 0
    changed = 0
    for m in SVG_RE.finditer(html):
        new = rebrand_svg(m.group(0), counters)
        out.append(html[last:m.start()])
        if new != m.group(0):
            changed += 1
        out.append(new)
        last = m.end()
    out.append(html[last:])
    html = "".join(out)
    # section markers become principal quantum numbers
    html, n = re.subn(r'(<span class="scard__num">)§\s*0?(\d+)(</span>)', r"\1n = \2\3", html)
    open(path, "w", encoding="utf-8").write(html)
    return changed, n


def main():
    for page in PAGES:
        changed, markers = rebrand_page(os.path.join(BASE, page))
        print(f"{page}: {changed} svgs redrawn, {markers} section markers renumbered")
    open(os.path.join(BASE, "assets", "favicon.svg"), "w", encoding="utf-8").write(qbrand.favicon())
    print("favicon.svg rewritten")


if __name__ == "__main__":
    main()
