#!/usr/bin/env python3.12
"""Apply the cosmic theme and the wave canvases to the cloned BasedNode pages.

Every edit asserts its anchor, so a miss aborts instead of silently skipping.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

CANVAS = ('<canvas data-quantum-wave="{mode}" data-opacity="{op}" data-speed="{speed}"'
          '{extra} aria-hidden="true"></canvas>')

DIVIDER = ('    <div class="wave-divider" aria-hidden="true">\n'
           '      ' + CANVAS.format(mode="tunneling", op="0.65", speed="0.9", extra="") + '\n'
           '    </div>\n')


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return fh.read()


def write(name, text):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as fh:
        fh.write(text)


def once(text, old, new, label):
    assert text.count(old) == 1, f"{label}: expected 1 match, got {text.count(old)}"
    return text.replace(old, new, 1)


def canvas(mode, op, speed, extra=""):
    return CANVAS.format(mode=mode, op=op, speed=speed, extra=extra)


def common(text, name):
    text = once(text, 'data-theme="light"', 'data-theme="dark"', f"{name} theme")
    m = re.search(r'[ \t]*<link rel="stylesheet" href="assets/styles\.css[^"]*" />\n', text)
    assert m, f"{name}: styles.css link not found"
    text = text[:m.end()] + '  <link rel="stylesheet" href="assets/theme-cosmic.css" />\n' + text[m.end():]
    assert text.count("</body>") == 1, f"{name}: </body> count"
    text = text.replace("</body>", '  <script src="assets/quantum-waves.js" defer></script>\n</body>', 1)
    return text


def add_bg_canvas(text, section_open, mode, op, speed, extra, label):
    """Turn a section into a wave background: add the class and a canvas as first child."""
    assert text.count(section_open) == 1, f"{label}: section anchor"
    new_open = section_open.replace('class="', 'class="wave-bg ', 1)
    text = once(text, section_open, new_open, f"{label} class")
    text = once(text, new_open, new_open + "\n      " + canvas(mode, op, speed, extra), f"{label} canvas")
    return text


def main():
    # ---------- index ----------
    t = common(read("index.html"), "index")
    t = once(t, '<section class="hero">',
             '<section class="hero">\n      '
             + canvas("double-slit", "0.30", "0.65", ' data-gain="0.95" data-mix="0.55" data-scale="0.45"'),
             "index hero")
    for anchor in ('<section class="section" id="who">', '<section class="section" id="pricing">'):
        t = once(t, anchor, DIVIDER + "    " + anchor, f"index divider before {anchor}")
    t = add_bg_canvas(t, '<section class="section" id="faq">', "harmonic", "0.20", "0.32",
                      ' data-scale="0.45"', "index faq")
    write("index.html", t)

    # ---------- services ----------
    t = common(read("services.html"), "services")
    t = once(t, '<section class="pagehead pagehead--prism">',
             '<section class="pagehead pagehead--prism">\n      '
             + canvas("talbot", "0.24", "0.5", ' data-scale="0.45"'), "services pagehead")
    m = re.search(r'<section class="section">\n(?=(?:.|\n){0,400}?inc_title)', t)
    assert m, "services: inc section not found"
    t = add_bg_canvas(t, m.group(0).rstrip("\n"), "harmonic", "0.18", "0.3",
                      ' data-scale="0.45"', "services inc")
    write("services.html", t)

    # ---------- about ----------
    t = common(read("about.html"), "about")
    t = once(t, '<section class="pagehead">',
             '<section class="pagehead">\n      '
             + canvas("double-slit", "0.22", "0.5", ' data-scale="0.45"'), "about pagehead")
    t = once(t, '<div class="grid grid--3">', '<div class="grid grid--4">', "about grid")
    start = t.index('<div class="grid grid--4">')
    third = -1
    for _ in range(3):
        third = t.index("</article>", third + 1)
    assert third > start, "about: third card not after the grid"
    card = ('\n          <article class="card card--wave" aria-hidden="true">\n'
            '            ' + canvas("aharonov-bohm", "0.95", "0.8") + '\n'
            '          </article>')
    t = t[:third + len("</article>")] + card + t[third + len("</article>"):]
    write("about.html", t)

    # ---------- contact ----------
    t = common(read("contact.html"), "contact")
    t = once(t, '<section class="pagehead pagehead--prism">',
             '<section class="pagehead pagehead--prism">\n      '
             + canvas("harmonic", "0.18", "0.3", ' data-scale="0.45"'), "contact pagehead")
    write("contact.html", t)

    # ---------- 404 ----------
    t = read("404.html").replace('data-theme="light"', 'data-theme="dark"', 1)
    write("404.html", t)

    for name in ("index.html", "services.html", "about.html", "contact.html"):
        text = read(name)
        print(f"{name:14s} canvases={text.count('data-quantum-wave')} "
              f"theme-cosmic={'yes' if 'theme-cosmic.css' in text else 'NO'} "
              f"engine={'yes' if 'quantum-waves.js' in text else 'NO'}")


if __name__ == "__main__":
    sys.exit(main())
