# Sources and files

> Every external figure on this site traces to one of these sources. Every other number comes from the models in the repository.

## Sources

<!-- sources -->

## Repository map

| Path | What is in it |
|---|---|
| `design/params.json` | Every input, for both satellites, the economics and the scenarios |
| `design/requirements.csv`, `design/open_items.csv`, `design/sources.json` | Requirements, open items and sources |
| `sim/model.py` | The physics and cost models: orbit, radiator, Monte Carlo, transients, economics, pathfinder |
| `sim/run_all.py`, `sim/facts.py`, `sim/test_model.py` | Run everything, format the numbers, check them |
| `cad/pathfinder/parts.scad`, `cad/reference/parts.scad` | Parametric OpenSCAD models |
| `cad/build.py`, `cad/exports/` | Renders every part to STL, writes the assemblies, checks mass and envelope |
| `bom/pathfinder_bom.csv`, `bom/program_costs.csv` | Parts list and programme costs |
| `docs/` | These pages as Markdown, plus two appendices on the optional CubeSat. `docs/src/` holds the sources with placeholders |
| `site/` | The website: `build.py`, the page sources and the built `index.html` |
| `tools/` | Content layer, model cross-check and figure scripts |

## Rebuild everything

```
python3 sim/run_all.py        # models  -> out/model.json
(cd cad && npm install)       # once: OpenSCAD compiled to WebAssembly
python3 cad/build.py          # CAD     -> cad/exports/*.stl, out/cad.json
python3 sim/test_model.py     # checks
python3 tools/content.py      # docs    -> docs/*.md
python3 site/build.py         # website -> site/index.html
```

## How the numbers stay consistent

One file holds every input. One script turns inputs into results. The documents and the website read those results and contain no typed-in numbers of their own, apart from quoted sources. The website's live calculators run a JavaScript copy of the model, and `tools/crosscheck.mjs` compares it with the Python results on every build.
