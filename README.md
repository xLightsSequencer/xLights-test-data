# xLights-test-data

Synthetic, generated inputs for the [xLights](https://github.com/xLightsSequencer/xLights)
regression tests. Nothing here is real show content.

- `shows/<name>/` – a show folder (`xlights_rgbeffects.xml`, `xlights_networks.xml`)
  plus the `.xsq` sequences rendered against it.
- `tools/gen_<name>.py` – the generator for that show. The generated files are
  committed so tests never need Python; re-run the generator only when you
  deliberately change the corpus.

Expected render output is **not** stored here. The xLights repo keeps a small text
manifest of content hashes (`tests/render/manifest-<name>.txt`) and pins the
revision of this repo it was generated from (`tests/render/data.version`), so a
change in render output and the matching manifest change land in one PR.

Run the render tests from an xLights checkout:

    tests/render/run.sh --bin <path to xLights> --data <path to this repo>

## Shows

- `basic` – three tiny models (20x20 matrix, 50-node line, 16x20 tree), one
  sequence per effect, plus layer-blend, canvas-effect, transition and layer blur
  sequences.
  2 seconds at 50 ms per sequence.
