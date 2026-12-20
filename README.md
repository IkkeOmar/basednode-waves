# BasedNode — cosmic redesign preview

A redesign of [basednode.xyz](https://www.basednode.xyz) with a dark cosmic theme and
subtle quantum-wave backgrounds. It is a preview only: nothing here is deployed to the
production domain.

The pages are a clone of the live site (same markup, copy, i18n and behaviour), with
three things added.

## What changed

**`assets/theme-cosmic.css`** — a theme layer loaded after `styles.css`. It remaps the
design tokens to the cosmic palette (`#0b0d17` background, `#7c5cfc` purple, `#38bdf8`
cyan) for both theme states, and turns `.card` and `.sys` into glass panels
(`rgba(15, 20, 35, 0.55)`, `backdrop-filter: blur(18px)`, hairline border).

**`assets/quantum-waves.js`** — a zero-dependency canvas engine. Any
`<canvas data-quantum-wave="...">` initialises itself; modes are `double-slit`,
`tunneling`, `harmonic`, `aharonov-bohm` and `talbot`. Data attributes: `data-opacity`,
`data-speed`, `data-gain`, `data-mix` (0 = purple, 1 = cyan), `data-v0` (barrier height
for tunneling) and `data-scale` (size of the off-screen pixel field, i.e. CPU cost).

**Placements** — `apply-waves.py` adds the canvases and the theme link to the four pages:

| Page | Placement | Mode |
| --- | --- | --- |
| index | hero background | double-slit |
| index | two section dividers | tunneling |
| index | FAQ section background | harmonic |
| services | page header background | talbot |
| services | "the parts that do not change" background | harmonic |
| about | page header background | double-slit |
| about | decorative card in the first card row | aharonov-bohm |
| contact | page header background | harmonic |

## Engine notes

Three changes were made to the engine as it was handed over:

- **double-slit was a still image.** The summed magnitude of two equal-frequency sources
  is time-invariant, so the mode rendered one frame and never changed. The relative
  phase now drifts with time as well as the pointer (`time * 0.9`), which makes the
  fringes move.
- **`data-scale`** was added. The field buffer was a fixed 220 columns (150 on narrow
  screens); background canvases now use `0.45`, which is where the CPU cost drops
  without the upscale becoming visible.
- **`window.QuantumWaves`** was added, with `instances`, `pause()`, `resume()` and
  `destroy()`, because the handover notes assumed an instance API that the file did not
  have. Each instance also exposes `pause`, `resume` and `destroy`.

Canvases pause themselves through an `IntersectionObserver` when they scroll out of
view, and with `prefers-reduced-motion: reduce` the engine paints one static frame and
starts no loop. Background canvases are `pointer-events: none`, so links and buttons
stay clickable.

## Preview

    python3 -m http.server 8000
    # then open http://localhost:8000/

Screenshots of the current build are in `docs/`.

## Not included

The live site keeps its warm palette and light theme; this preview is dark-only by
design, because the wave engine paints on `#0b0d17`.
