# Cold Sky

**A gigawatt in orbit doesn't need giant radiators.** Chips cooled by 45 °C liquid shed their heat through a radiator one-third the size of the solar array that powers them. This repository sizes a production compute satellite, scales it to a gigawatt, sets the bill against a data center on the ground, and lays out how each claim gets proven.

Revision E, 4 December 2026. Concept design. Nothing here is flight-qualified.

![CS-200 reference satellite](docs/figures/reference.png)

## At a glance

- **CS-200**, the production unit: 187 kW of chips, 330 m² of radiator (230 m² in the hot-chip variant), 4.1 t.
- **One gigawatt** takes 5,348 satellites and 149 to 223 Starship flights.
- **Break-even** needs launch at about $265 per kg and satellites built at $450 per kg. Today orbit costs about twice the ground.
- **Proof ladder**: one radiator wing section in a vacuum chamber, then a few kilowatts in orbit, then the first CS-200s.
- **Appendix**: an optional 16U CubeSat flight with full CAD, parts list and build guide.

## Read it

Start with the website in `site/` (open `site/index.html` through a local web server, see below), or read the same pages as Markdown:

1. [Physics](docs/01-physics.md)
2. [Reference design](docs/02-design.md): CS-200 and its hot-chip variant
3. [Thermal proof](docs/03-thermal.md)
4. [Economics](docs/04-economics.md): one gigawatt, learning curve, launch cadence
5. [Outlook](docs/05-outlook.md): scenarios to 2040
6. [Benchmarks](docs/06-benchmarks.md): SpaceX AI1, Google Suncatcher, Starcloud, the Space Station
7. [Proof ladder](docs/07-proof.md)
8. [Background](docs/08-background.md): SAT GUS and the Starlink line
9. [Open items](docs/09-open.md)
10. [Sources and files](docs/10-sources.md)

Appendices: [A. Optional CubeSat flight](docs/appendix-pathfinder.md) · [B. Building the CubeSat](docs/appendix-build.md)

## Run it

Python 3.10 or later with numpy, markdown and matplotlib. Node 18 or later for the CAD renderer and the model cross-check.

```
python3 sim/run_all.py        # models  -> out/model.json
(cd cad && npm install)       # once: OpenSCAD compiled to WebAssembly
python3 cad/build.py          # CAD     -> cad/exports/*.stl, out/cad.json
python3 sim/test_model.py     # 51 checks on the models and the CAD envelope
node tools/crosscheck.mjs     # the website's JavaScript model against Python
python3 tools/content.py      # docs    -> docs/*.md
python3 site/build.py         # website -> site/index.html
python3 -m http.server --directory site 8000   # then open http://localhost:8000
```

`make all` runs the lot.

Every input lives in `design/params.json`. Change a number there and everything downstream follows: the simulations, the CAD, the mass check, the documents and the website.

To open the CAD by hand, load `cad/pathfinder/assembly_deployed.scad` or `assembly_stowed.scad` in OpenSCAD. Each part is a module in `cad/pathfinder/parts.scad`, and `cad/exports/` holds an STL of every part.

## Publish to xlt.pw

The site is published at https://xlt.pw/cold-sky/ as a copy of `site/` in the [`xlt.pw`](https://github.com/xaviertorgerson/xlt.pw) repo. Everything it needs is in `site/`, including the fonts and three.js in `site/vendor/`, so it runs on any static host. After a change here:

```
python3 site/build.py
python3 tools/og_image.py site        # only if the home page changed
rm -rf ../xlt.pw/cold-sky && mkdir ../xlt.pw/cold-sky && (cd site && tar cf - --exclude=src --exclude=build.py .) | (cd ../xlt.pw/cold-sky && tar xf -)
cd ../xlt.pw && git checkout -b cold-sky-sync && git add edge-on && git commit -m "cold-sky: sync with the cold-sky repo"
```

Then open a pull request to `main`. GitHub Pages publishes `main`.

## What is in the box

| Path | Contents |
|---|---|
| `design/` | Inputs, requirements, open items, sources |
| `sim/` | Orbit, radiator, Monte Carlo, transients, economics, scenarios and pathfinder models, with tests |
| `cad/` | Parametric OpenSCAD for both satellites, assemblies, STL exports, mass and envelope checks |
| `bom/` | Pathfinder parts list and programme costs |
| `docs/` | The ten chapters, generated from `docs/src/` |
| `site/` | The website and its sources |
| `tools/` | Content layer, cross-check, figure scripts |

## Honest limits

- The models agree with each other and with published figures. Only tests check them against hardware.
- Most prices are estimates. The parts list marks which ones are published.
- Orbit is not cheaper than the ground today. It breaks even at about $265 per kg to orbit with satellites built in volume. See `docs/04-economics.md`.
- The hot-chip variant assumes a space computer that accepts 65 °C coolant. None has published that limit.
- A design review by people who have flown hardware comes before any metal is cut.

See `LICENSE-NOTE.md` before you reuse anything.
