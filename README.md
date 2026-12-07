# PhysaRoute

**Slime-mould (*Physarum polycephalum*) transport networks for flood-resilient hospital access, grown on the real road networks of five Indian cities: Delhi, Mumbai, Bengaluru, Hyderabad and Chennai.**

PhysaRoute asks a practical question: which road backbone keeps metro stations connected to hospitals as a city floods? It compares three families of method on identical data in every city:

- **The original model.** The unmodified [MoeBuTa/SlimeMould](https://github.com/MoeBuTa/SlimeMould) cellular automaton.
- **Physarum flow models.** The canonical Tero et al. (2010) flow-conductance model, and our extension **HARP** (hazard-aware resilient Physarum).
- **Conventional graph algorithms.** Steiner, minimum spanning tree (MST) and Dijkstra designs.

An interactive web lab lets you pick a city, grow the networks, flood it and score the results live.

![Overview: HARP network over Delhi with the water level at 209.2 m](docs/screenshots/overview.png)

## Problem

Emergency planners need a road backbone that is:

- **short enough** to prioritise, protect and clear;
- **direct enough** to keep stations close to hospitals;
- **redundant and away from flood-prone roads**, so that access survives rising water.

Minimum-length designs such as Steiner trees are fragile, while maximum-redundancy designs such as the union of all shortest paths are too large to prioritise. Indian metro cities make this concrete. The Yamuna at Delhi's Old Railway Bridge reached a record 208.66 m on 13 July 2023; Santacruz in Mumbai recorded 944 mm of rain on 26 July 2005; Chennai (December 2015), Hyderabad (October 2020) and Bengaluru (September 2022) all had roads under water for days. Sources are listed in [`docs/RESEARCH.md`](docs/RESEARCH.md#8-references).

## Biological inspiration

The plasmodium of *P. polycephalum* is a network of tubes. Tubes that carry more cytoplasmic flow thicken and idle tubes decay, so the organism prunes itself to networks that balance length, transport efficiency and fault tolerance (Tero et al., 2010). It also avoids light and salt, keeps a memory of past stimuli in the pattern of its tube diameters (Kramar & Alim, 2021), and regrows around damage. HARP maps each of these behaviours to one engineering mechanism and tests each mechanism by ablation.

| Organism | HARP mechanism |
| --- | --- |
| Flow-driven tube reinforcement and decay | dD/dt = f(\|Q\|) − γD with f(Q) = Q^μ/(1+Q^μ), Kirchhoff flow on the road graph |
| Photo-avoidance / chemorepulsion | Effective length L′ = L(1 + α·hazard), hazard from elevation-based flood onset |
| Food quality drives foraging | Station sources weighted by metro lines served; hospital sinks weighted by beds × distance decay |
| Oscillatory streaming averages many flow states | k flow patterns per step with mean feedback (one sparse LU factorisation, k solves) |
| Tube-diameter memory | Warm start after roads flood (surviving tubes keep their conductance) |
| Local regrowth near wounds | One-off sub-threshold conductance kick to links within 3 km of the damage |

## What the original repository does

We audited the original code line by line before building on it. It is a lattice cellular automaton:

- **Agents.** Slime cells carry a pheromone value and spawn toward a target food.
- **Network.** When a food is reached, it is linked to the nearest food already reached, so the network is a greedy nearest-reached-food tree.
- **Missing biology.** The readme describes flow, conductance, reinforcement and pruning, but the code has none of them: `remove_slime_cell` is never called.

PhysaRoute imports this code unchanged as Baseline A and routes its links along roads so that it can be scored on the same graph.

## Key features

- **Five cities, one registry.** Each city is an entry in `physaroute/config.py` with its bounding box, metro system, water bodies and flood event. Every pipeline command, API endpoint and page takes a city.
- **Real-world data, stored in the repository.** OpenStreetMap roads (motorway to secondary), hospitals, and metro, light-rail and monorail routes and stations, plus void-filled SRTM 90 m elevation, for every city. The processed networks contain:

  | City | Road junctions | Road links | Road km | Metro stations | Hospitals |
  | --- | --- | --- | --- | --- | --- |
  | Delhi | 4,417 | 6,357 | 2,028 | 183 | 85 |
  | Mumbai | 4,237 | 6,381 | 1,403 | 99 | 94 |
  | Bengaluru | 3,240 | 4,744 | 1,687 | 80 | 132 |
  | Hyderabad | 2,977 | 4,452 | 1,325 | 63 | 80 |
  | Chennai | 1,956 | 2,909 | 919 | 75 | 62 |

- **Flood model.** A connected-bathtub model computed with the priority-flood algorithm, grown outward from each city's lowest ground: the Yamuna floodplain, the sea and creeks, the Musi valley and the valley floors.
- **One shared Physarum engine** serves both the Tero 2010 baseline and HARP, with sparse Kirchhoff solves and the same network readout for every variant.
- **Seven conventional baselines:** Steiner (Mehlhorn), hazard-weighted Steiner, Steiner with bridge augmentation, terminal MST, nearest-hospital Dijkstra forest, all-pairs Dijkstra union, and a Steiner tree re-solved after every flood stage.
- **Reproducible experiments.** 427 runs, cached per city by a hash of their configuration; a batch can be interrupted and resumed.
- **Statistics.** 95% t-intervals, paired Wilcoxon signed-rank tests per city, and tests pooled over all city × seed pairs.
- **Interactive web lab.**
  - A city switcher in the sidebar.
  - Live simulation with play, pause, step, restart, parameter sliders and mid-run flooding.
  - Side-by-side model comparison with live scoring.
  - A data-layer explorer.
  - Results dashboards per city and across cities.
  - An experiment launcher with CSV, JSON and GeoJSON export.

| Live simulation in Mumbai after closing roads below 4.8 m | Chennai data layers with roads flooded at 6.4 m |
| --- | --- |
| ![Live simulation](docs/screenshots/simulation.png) | ![Chennai environment](docs/screenshots/environment.png) |

## Results

All numbers come from the 427 stored runs in `results/<city>/runs/`. They are aggregated into [`results/summary.json`](results/summary.json) and [`results/report.md`](results/report.md) (cross-city) and into `results/<city>/summary.json` and `results/<city>/report.md` (per city, with 95% intervals) by `python -m physaroute.pipeline report`. A test checks that each published summary matches its run files.

![Network length, access stretch, fault tolerance and flood resilience in each city](results/figures/cities_comparison.png)

**Flood resilience index** (mean share of demand still reaching a hospital over 24 water levels; mean over seeds 0–9 for Tero and HARP, seeds 0–2 for the original model):

| Method | Delhi | Mumbai | Bengaluru | Hyderabad | Chennai |
| --- | --- | --- | --- | --- | --- |
| Original SlimeMould (lattice CA) | 0.972 | 0.954 | 0.991 | 0.986 | 0.988 |
| Tero 2010 Physarum | 0.839 | 0.904 | 0.894 | 0.976 | 0.929 |
| **HARP (proposed)** | 0.907 | 0.974 | 0.986 | 0.998 | 0.996 |
| HARP, k = 8 | 0.953 | 0.987 | 0.996 | 0.998 | 0.998 |
| Steiner tree | 0.968 | 0.953 | 0.994 | 0.998 | 0.993 |
| Hazard-weighted Steiner | 0.979 | 0.985 | 0.996 | 0.996 | 0.996 |
| Steiner + bridge augmentation | 0.982 | 0.976 | 0.998 | 0.999 | 0.995 |
| All-pairs Dijkstra union | 0.997 | 1.000 | 1.000 | 1.000 | 0.999 |

**Share of terminal pairs connected** (every Steiner, MST and Dijkstra-union design connects all pairs, 1.000):

| Method | Delhi | Mumbai | Bengaluru | Hyderabad | Chennai |
| --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 1.000 | 1.000 | 1.000 | 0.986 | 1.000 |
| Tero 2010 | 0.732 | 0.815 | 0.766 | 0.908 | 0.865 |
| **HARP** | 0.887 | 0.983 | 0.985 | 1.000 | 0.996 |
| HARP, k = 8 | 0.961 | 0.999 | 0.996 | 1.000 | 1.000 |

**Network length, km** (lower is cheaper to protect):

| Method | Delhi | Mumbai | Bengaluru | Hyderabad | Chennai |
| --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 426 | 302 | 382 | 224 | 206 |
| Tero 2010 | 364 | 288 | 349 | 226 | 202 |
| **HARP** | 355 | 282 | 343 | 207 | 185 |
| Steiner tree | 333 | 249 | 320 | 186 | 167 |
| Hazard-weighted Steiner | 338 | 258 | 318 | 194 | 170 |

![Results dashboard for Delhi](docs/screenshots/results.png)

### Findings

- **HARP beats Tero 2010 on flood resilience in every city.** Pooled over 50 city × seed pairs, HARP's resilience is higher in all 50 (mean +0.064, p = 1.8 × 10⁻¹⁵), it connects more terminal pairs in all 50 (+0.153), and its network is on average 11.5 km shorter (p = 2 × 10⁻⁷) and less flood-exposed (−0.042, p = 8 × 10⁻¹⁰).
- **HARP pays for this with less redundancy.** Its fault tolerance is lower than Tero's in all 50 pairs (−0.340), and its mean pair stretch is higher in all 50 (+0.086). Tero keeps more loops but leaves more terminals cut off.
- **HARP does not beat the Steiner baselines.** A Steiner tree is 18–33 km shorter than HARP in every city and connects every terminal pair. On resilience the best Steiner variant is ahead of HARP in four cities: by 0.075 in Delhi (0.982 against 0.907), 0.011 in Mumbai, 0.012 in Bengaluru and 0.002 in Hyderabad. Chennai is the only city where HARP is level with or above every Steiner variant (0.996, ahead by less than 0.001). The main reason is connectivity: in Delhi HARP connects 88.7% of terminal pairs, so some demand is lost before any road floods. HARP's one structural advantage over the trees is redundancy: its fault tolerance is 0.25–0.52, against 0 for every tree.
- **More flow patterns per step help, but do not close the gap.** Using k = 8 instead of k = 4 raises pooled resilience by 0.014 (p = 1 × 10⁻⁵) and connectivity by 0.021 (p = 5 × 10⁻⁶), at the cost of fault tolerance (−0.029, p = 0.02). In Delhi it reaches 0.953, still below both Steiner variants.
- **Rising five-stage flood with online adaptation.** HARP's mean service is higher than Tero's in all 25 city × seed pairs (+0.047, p = 6 × 10⁻⁸; k = 8: +0.058). Per city, n = 5 gives p = 0.0625, the smallest value a two-sided Wilcoxon test can reach with five pairs. Fixed Steiner designs still beat HARP in four of five cities (Bengaluru is the exception), and in Mumbai they are far ahead: mean service 0.989 for the hazard-weighted Steiner tree against 0.814 for HARP. At Mumbai's highest stage every adaptive strategy, including the Steiner tree re-solved at each stage, bottoms out at the same worst-case service of 0.659 (HARP 0.654), while the fixed hazard-weighted tree keeps 0.966. The flood splits Mumbai's road graph into many pieces, and the adaptive strategies only keep the largest piece connected; trees built on the intact graph still link stations to hospitals inside the smaller pieces.
- **A cold restart is not a free win.** Restarting all surviving tubes gives the highest Physarum service in every city, but it does so by using 448–876 km of road during the flood, 2.9 to 3.8 times HARP's 152–305 km.
- **Against the original model**, HARP is shorter in every city (by 17–71 km) and more resilient in Mumbai, Hyderabad and Chennai. The original is more resilient in Delhi (0.972 against 0.907) and Bengaluru (0.991 against 0.986), largely because it connects every terminal pair there. It had three seeds per city, too few for a paired test.

![Online adaptation during a five-stage flood in Delhi](docs/screenshots/dynamic-flood.png)

Full tables, ablation, sensitivity and the testing report are in [`docs/RESULTS.md`](docs/RESULTS.md). The maths, the research gap and the limitations are in [`docs/RESEARCH.md`](docs/RESEARCH.md).

## Research gap

Physarum models have already been used for:

- risk-aware evacuation routes (Nagi et al., 2020);
- relief networks under uncertainty (Kropat & Meyer-Nieberg, 2014);
- highway and supply-chain design (Zhang et al., 2015; 2017);
- living slime mould grown on maps with flooded regions (Adamatzky et al., 2013).

Our search covered web and arXiv sources and was not a systematic review. Within it, we found no work that combines all four of the following:

- a Tero-type conductance model on real urban road graphs of several cities;
- flood-exposure-weighted tube costs;
- progressive flood failures with warm-start recovery from retained conductance;
- evaluation against the original agent model and against Steiner, MST and Dijkstra baselines.

The contribution is that integration and its controlled evaluation, not a new algorithm with proven guarantees.

## Technology stack

| Layer | Technology |
| --- | --- |
| Simulation and analysis | Python 3.11+, NumPy, SciPy (sparse LU, csgraph, KD-tree), NetworkX, pandas, Matplotlib |
| Backend | FastAPI and Uvicorn |
| Front end | Vanilla ES modules with no build step: HTML Canvas for networks, SVG for charts, MathML for equations |
| Data | OpenStreetMap via the Overpass API, SRTM via OpenTopoData |
| Testing | pytest |

## Architecture

```
config.py (city registry) ─► data/fetch.py ─► data/raw/<city>/ (OSM roads, hospitals, metro; SRTM grid)
                             data/build.py ─► data/processed/<city>_network.json (graph, terminals, flood onset, hazard)
                                                   │
                 ┌─────────────────────────────────┼──────────────────────────┐
        models/original.py                 models/physarum.py          models/baselines.py
        (upstream CA, unmodified)          (Tero 2010 + HARP)          (Steiner, MST, Dijkstra)
                 └──────────────► boolean mask of road links ◄────────────────┘
                                                   │
metrics.py ─► experiments.py (per-city hash-cached runs) ─► report.py (per-city stats, pooled tests, figures)
                                                   │
api.py (FastAPI, ?city= on every endpoint: live sessions, batch jobs, exports) ─► web/ (canvas + SVG UI)
```

```
physaroute/
├── physaroute/          Python package
│   ├── data/            fetch.py, build.py
│   ├── models/          original.py, physarum.py, baselines.py
│   ├── network.py  metrics.py  experiments.py  report.py  api.py  pipeline.py  config.py
├── web/                 index.html, css/, js/
├── data/raw/<city>/     cached OpenStreetMap and SRTM downloads (ODbL / public domain)
├── results/             summary.json, report.md, figures/cities_comparison.png
│   └── <city>/          runs/*.json, summary.json, report.md, table_*.csv, figures/
├── tests/               pytest suite
└── docs/                RESEARCH.md, RESULTS.md, screenshots/
```

## Installation

You need Python 3.11 or newer (developed on 3.13) and Git.

```bash
git clone https://github.com/shivamrana112/physaroute.git
cd physaroute
python -m venv .venv
```

Activate the environment. On Windows:

```powershell
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Then install the dependencies:

```bash
pip install -r requirements.txt
```

The original SlimeMould repository has no licence file, so it is not redistributed here. Clone it yourself into the project folder, where it is git-ignored. It is needed for Baseline A:

```bash
git clone https://github.com/MoeBuTa/SlimeMould original_slimemould
```

You can also keep it next to the project folder, or anywhere else with the `PHYSAROUTE_ORIGINAL_REPO` environment variable.

Build the processed networks:

```bash
python -m physaroute.pipeline data
```

The raw OpenStreetMap and SRTM downloads for all five cities are included, so this takes seconds. `--cities delhi,mumbai` limits it to some cities, and `--force` re-downloads from the public APIs (slow, and OSM edits mean the result will not match exactly).

## Running

```bash
python -m physaroute.pipeline serve --port 8000
```

This starts the web lab at http://127.0.0.1:8000. Choose the city in the sidebar; `?city=mumbai` in the URL also works.

```bash
python -m physaroute.pipeline test
```

This runs the pytest suite (29 tests).

```bash
python -m physaroute.pipeline experiments all --workers 8
```

This runs every experiment in every city, reusing the stored runs. Groups (`main`, `transfer`, `dynamic`, `ablation`, `sensitivity`, `original`) and `--cities` can be selected.

```bash
python -m physaroute.pipeline report
```

This rebuilds every summary, CSV table, report and figure.

The run cache is keyed by city, method, seed and parameter overrides. Delete `results/<city>/runs/` to recompute a city from scratch; the original model is the slowest method.

### Five-minute demo

1. **Overview.** Pick Delhi, drag the water level to about 209 m (just above the July 2023 record) and switch between HARP, Tero 2010, Steiner and Original.
2. **City environment.** Pick Chennai or Mumbai, turn on the elevation and flood-exposure layers and move the water level.
3. **Live simulation.** Press **Play**, then close roads below a few metres and watch the network re-route. Repeat with **Original lattice**.
4. **Algorithm lab.** Run Tero 2010 against HARP, flood both, then press **Score both networks**.
5. **Results** and **Experiments.** Browse the tables for each city, then launch a new batch and export the runs.

## Licensing and attribution

- **Our code** (PhysaRoute source, web app, tests and documentation) is released under the [MIT licence](LICENSE). Third-party components and data are listed in [NOTICE](NOTICE).
- **[MoeBuTa/SlimeMould](https://github.com/MoeBuTa/SlimeMould)** by Wenxiao Zhang (CITS4403, The University of Western Australia, 2022) provides the baseline cellular automaton. The repository has no licence file, so none of its code or data files are included. Users clone it from its source, and PhysaRoute imports it unmodified for academic comparison, with attribution.
- **OpenStreetMap data** in `data/raw/<city>/osm_*.json` is © OpenStreetMap contributors and available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/). Networks and results derived from it are shared under the same terms.
- **SRTM 90 m elevation** in `data/raw/<city>/dem_grid.json` (NASA/USGS, public domain) was retrieved through the [OpenTopoData](https://www.opentopodata.org/) API.

## References

1. Tero, A. et al. (2010). Rules for biologically inspired adaptive network design. *Science* 327, 439–442. doi:10.1126/science.1177894
2. Tero, A., Kobayashi, R., Nakagaki, T. (2007). A mathematical model for adaptive transport network in path finding by true slime mold. *J. Theor. Biol.* 244, 553–564. doi:10.1016/j.jtbi.2006.07.015
3. Nakagaki, T., Yamada, H., Tóth, Á. (2000). Maze-solving by an amoeboid organism. *Nature* 407, 470. doi:10.1038/35035159
4. Bonifaci, V., Mehlhorn, K., Varma, G. (2012). Physarum can compute shortest paths. *J. Theor. Biol.* 309, 121–133. doi:10.1016/j.jtbi.2012.06.017
5. Kramar, M., Alim, K. (2021). Encoding memory in tube diameter hierarchy of living flow network. *PNAS* 118(10), e2007815118. doi:10.1073/pnas.2007815118
6. Adamatzky, A. et al. (2013). Are motorways rational from slime mould's point of view? *IJPEDS* 28(3), 230–248. doi:10.1080/17445760.2012.685884
7. Nagi, Y., Abe, S., Yamamoto, K. (2020). Method for deriving evacuation routes considering disaster risk. *J. Information Processing* 28, 1065–1072. doi:10.2197/ipsjjip.28.1065
8. Zhang, X. et al. (2015). A biologically inspired network design model. *Sci. Rep.* 5, 10794. doi:10.1038/srep10794
9. Barnes, R., Lehman, C., Mulla, D. (2014). Priority-flood: an optimal depression-filling and watershed-labeling algorithm for digital elevation models. *Computers & Geosciences* 62, 117–127. doi:10.1016/j.cageo.2013.04.024
10. Mehlhorn, K. (1988). A faster approximation algorithm for the Steiner problem in graphs. *Inf. Process. Lett.* 27(3), 125–128. doi:10.1016/0020-0190(88)90066-X

The complete list of references, including the sources for each city's flood event, is in [`docs/RESEARCH.md`](docs/RESEARCH.md#8-references).

## Acknowledgements

- Wenxiao Zhang (MoeBuTa) for the original SlimeMould project.
- The OpenStreetMap contributors, the Overpass API operators, and the OpenTopoData project.
- The *Physarum* research community, whose models this project builds on.

This project was developed as an Experiential Learning project in Bioinspired Engineering.
