"""Regenerate only the service figures, leaving every other svg alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qfigs  # noqa: E402

BASE = os.path.dirname(HERE)
PAGES = ("index.html", "services.html", "about.html", "contact.html")
FIG_KEYS = {
    "f_mc_t1": "v3_missed-call", "f_loc_b": "v3_local", "f_mkt_b": "v3_marketing",
    "f_wf_b": "v3_workflow", "f_ag_c1": "v3_agents", "f_dig_b": "v3_digital",
    "f_pip_b": "v3_pipelines", "f_cst_t": "v3_cost", "f_hst_b": "v3_hosting",
    "f_prd_t1": "v3_products", "f_sec_b": "v3_security",
    "cc_b": "case-cost", "cd_in": "case-docs", "ct_in": "case-triage",
    "fc_call": "faq-call", "fw_l1": "faq-who", "ft_1": "faq-time",
    "fp_1": "faq-pay", "fg_in": "faq-gdpr", "fa_a1": "faq-ai",
}
SVG_RE = re.compile(r"<svg\b.*?</svg>", re.S)
TEXT_RE = re.compile(r"<text\b.*?</text>", re.S)


def figure_key(svg):
    for probe, name in FIG_KEYS.items():
        if f'data-i18n="{probe}"' in svg:
            return name
    return None


def regen(svg):
    head = svg.split(">", 1)[0]
    cls = re.search(r'class="([^"]+)"', head)
    if not cls or cls.group(1) != "sfig":
        return svg
    key = figure_key(svg)
    if not key:
        return svg
    return qfigs.FIGS[key](qfigs.Texts(TEXT_RE.findall(svg)))


def main():
    for page in PAGES:
        path = os.path.join(BASE, page)
        html = open(path, encoding="utf-8").read()
        count = [0]

        def repl(m):
            new = regen(m.group(0))
            if new != m.group(0):
                count[0] += 1
            return new

        open(path, "w", encoding="utf-8").write(SVG_RE.sub(repl, html))
        print(f"{page}: {count[0]} figures regenerated")


if __name__ == "__main__":
    main()
