"""Build shots/figsheet.html: all 11 service figures on one dark page for review."""
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["missed", "local", "marketing", "workflow", "agents", "digital",
         "pipelines", "cost", "hosting", "products", "security"]

TOKENS = """:root { --bg:#0b0d17; --bg-2:#11142b; --bg-3:#171b36; --line:rgba(233,236,245,0.12);
  --line-2:rgba(233,236,245,0.22); --text:#e9ecf5; --text-2:#aab2c8; --text-3:#8088a0;
  --accent:#7c5cfc; --c-g2:#38bdf8; --c-g3:#818cf8; --surface:#11142b; }"""

CSS = """
body { margin:0; background:var(--bg); }
.g { display:grid; grid-template-columns: repeat(2, 470px); gap:0; padding:12px; }
.cell { border:1px solid var(--line); border-radius:10px; padding:8px; margin:6px; background:var(--bg-2); }
.nm { color:var(--accent); font: 600 12px system-ui; margin-bottom:4px; }
.sfig { width:100%; height:auto; display:block; }
.sfig text { font-family: system-ui, sans-serif; }
"""


def build():
    h = open(os.path.join(BASE, "index.html"), encoding="utf-8").read()
    figs = re.findall(r'<figure class="scard__fig">\s*(<svg class="sfig".*?</svg>)', h, re.S)
    cells = [f'<div class="cell"><div class="nm">{n}</div>{f}</div>'
             for n, f in zip(NAMES, figs)]
    html = (f'<!doctype html><meta charset="utf-8"><style>{TOKENS}{CSS}</style>'
            f'<div class="g">{"".join(cells)}</div>')
    open(os.path.join(BASE, "shots/figsheet.html"), "w", encoding="utf-8").write(html)
    print("sheet:", len(figs), "figures")


if __name__ == "__main__":
    build()
