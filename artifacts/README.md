# Quantum artifacts

Standalone pieces delivered as HTML, kept here verbatim so the originals are never lost.
Each one is zero-dependency and uses the dark cosmic palette.

- `artifact-double-slit.html` — full-bleed hero background, two-source interference, cursor phase modulation
- `artifact-tunneling.html` — section divider, Gaussian packet against a glass barrier, click to launch
- `artifact-aharonov-bohm.html` — ring card, pointer tunes the enclosed flux

`artifact-harmonic.html` and `artifact-talbot.html` were announced but never delivered.
The site already carries both as background field modes (`harmonic`, `talbot`) in
`assets/quantum-waves.js`; drop the files in here when they arrive.

## How they are used on the site

- The double-slit artifact became the `coherent` mode in `assets/quantum-waves.js`
  and drives the front-page hero.
- The tunneling and ring artifacts are ported in `assets/quantum-artifacts.js`
  and mount on `[data-quantum-divider]` and `[data-quantum-ring]`.
