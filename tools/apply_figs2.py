"""Drop the nine new service figures into the pages and add their Danish text."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qfigs2  # noqa: E402

BASE = os.path.dirname(HERE)
ORDER = ["missed-call", "local", "marketing", "workflow", "agents", "digital",
         "pipelines", "cost", "hosting", "products", "security"]

DA = {
    "f3_s1": "Henvendelse", "f3_s2": "Svar", "f3_s3": "Opfølgning",
    "f4_s1": "Ordre ind", "f4_s2": "Faktura", "f4_s3": "Færdig",
    "f5_s1": "Mål", "f5_s2": "kører selv", "f5_s3": "Klar", "f5_s4": "Spørg",
    "f6_l": "Forbundne værktøjer", "f6_r": "Én chat",
    "f7_l": "5 rå kilder", "f7_r": "1 ren tabel",
    "f8_b": "Før", "f8_a": "Efter",
    "f9_s1": "Online · EU", "f9_s2": "Backup 03:00", "f9_s3": "Alarm · SMS",
    "f10_s1": "Omfang", "f10_s2": "Byg", "f10_s3": "Dit",
    "f11_s1": "Scan", "f11_s2": "Rapport",
}


def apply(pages=("index.html", "services.html")):
    for page in pages:
        p = os.path.join(BASE, page)
        h = open(p, encoding="utf-8").read()
        pat = re.compile(r'(<figure class="scard__fig">\s*)(<svg class="sfig".*?</svg>)', re.S)
        hits = list(pat.finditer(h))
        if len(hits) != 11:
            print(page, "!! figures found:", len(hits))
            continue
        out, last = [], 0
        for i, m in enumerate(hits):
            out.append(h[last:m.start()])
            name = ORDER[i]
            if name in qfigs2.FIGS:
                out.append(m.group(1) + qfigs2.FIGS[name]())
            else:
                out.append(m.group(0))
            last = m.end()
        out.append(h[last:])
        open(p, "w", encoding="utf-8").write("".join(out))
        print(page, "figures updated:", len(hits))


def add_danish():
    """Insert the Danish strings in place so the dictionary keeps its formatting."""
    p = os.path.join(BASE, "assets/i18n.js")
    t = open(p, encoding="utf-8").read()
    block = "".join(f'\n      "{k}": {json.dumps(v, ensure_ascii=False)},'
                    for k, v in DA.items())
    for grp in ('"home"', '"services"'):
        gi = t.index(grp)
        di = t.index('"da": {', gi) + len('"da": {')
        t = t[:di] + block + t[di:]
    open(p, "w", encoding="utf-8").write(t)
    print("danish keys added:", len(DA), "x2")


if __name__ == "__main__":
    apply()
    add_danish()
