# PhysaRoute

**Slime-mould (*Physarum polycephalum*) transport networks for flood-resilient hospital access, grown on the real road network of Nanjing.**

PhysaRoute asks a practical question: which road backbone keeps every metro station connected to a hospital as the Yangtze floods the city? It compares three families of method on identical data:

- **The original model.** The unmodified [MoeBuTa/SlimeMould](https://github.com/MoeBuTa/SlimeMould) cellular automaton.
- **Physarum flow models.** The canonical Tero et al. (2010) flow-conductance model, and our extension **HARP** (hazard-aware resilient Physarum).
- **Conventional graph algorithms.** Steiner, minimum spanning tree (MST) and Dijkstra designs.

An interactive web lab lets you grow the networks, flood the city and score the results live.

![Overview: networks over Nanjing with a water-level slider](docs/screenshots/overview.png)

## Problem

Emergency planners need a road backbone that is:

- **short enough** to prioritise, protect and clear;
- **direct enough** to keep stations close to hospitals;
- **redundant and away from flood-prone roads**, so that access survives a rising river.

Minimum-length designs such as Steiner trees are fragile, while maximum-redundancy designs such as the union of all shortest paths are too large to prioritise. Nanjing makes this concrete: in July 2020 the Yangtze at the Nanjing gauge reached a record of about 10.3 m.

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

- **Real-world data.** OpenStreetMap roads (3,904 junctions, 6,010 links) and 70 hospitals, the 105 Nanjing metro stations from the original project, and SRTM 90 m elevation.
- **Flood model.** A connected-bathtub model computed with the priority-flood algorithm, grown outward from the Yangtze channel.
- **One shared Physarum engine** serves both the Tero 2010 baseline and HARP, with sparse Kirchhoff solves and the same network readout for every variant.
- **Seven conventional baselines:** Steiner (Mehlhorn), hazard-weighted Steiner, Steiner with bridge augmentation, terminal MST, nearest-hospital Dijkstra forest, all-pairs Dijkstra union, and a Steiner tree re-solved after every flood stage (oracle).
- **Reproducible experiments.** Runs are cached by a hash of their configuration, and a batch can be interrupted and resumed. Each analysis has its own seed set: main 0–9, held-out 10–19, sensitivity 0–2, ablation and dynamic 0–4.
- **Statistics.** Results are reported with 95% t-intervals, paired Wilcoxon signed-rank tests and rank-biserial effect sizes.
- **Interactive web lab.**
  - Live simulation with play, pause, step and restart.
  - Parameter sliders, and mid-run flooding.
  - Side-by-side model comparison with live scoring.
  - A data-layer explorer.
  - Results dashboards.
  - An experiment launcher with CSV, JSON and GeoJSON export.

| Live simulation after a flood at 8.5 m | Real-world data layers |
| --- | --- |
| ![Live simulation](docs/screenshots/simulation.png) | ![Nanjing environment](docs/screenshots/environment.png) |

## Verified results

All numbers come from the 166 stored runs in [`results/runs/`](results/runs). They are regenerated into [`results/report.md`](results/report.md) by `python -m physaroute.pipeline report`, and a test checks that the published summary matches the run files.

**Main comparison** (mean over seeds 0–9; the original model uses 5 seeds):

| Method | Length km | Access stretch ↓ | Fault tolerance ↑ | Flood exposure ↓ | Flood resilience ↑ |
| --- | --- | --- | --- | --- | --- |
| Original SlimeMould (lattice CA) | 358.0 | 1.304 | 0.439 | 0.160 | 0.982 |
| Tero 2010 Physarum | 323.3 | 1.173 | 0.705 | 0.171 | 0.920 |
| **HARP (proposed)** | **305.9** | **1.088** | 0.490 | **0.156** | 0.978 |
| Steiner tree | 274.3 | 1.105 | 0.000 | 0.167 | 0.983 |
| Hazard-weighted Steiner | 275.0 | 1.102 | 0.000 | 0.161 | 0.988 |
| Steiner + bridge augmentation | 515.3 | 1.053 | 0.982 | 0.162 | 0.992 |
| All-pairs Dijkstra union | 1,538.5 | 1.000 | 0.990 | 0.182 | 1.000 |

![Results dashboard](docs/screenshots/results.png)

**Findings.**

- **HARP vs Tero 2010** (10 paired seeds):

  | Measure | HARP − Tero | p |
  | --- | --- | --- |
  | Flood resilience | +0.059 | 0.002 |
  | Terminal connectivity | +0.147 | 0.002 |
  | Access stretch | −0.085 | 0.004 |
  | Flood exposure | −0.016 | 0.002 |
  | Network length | −17 km | 0.006 |
  | Fault tolerance (a cost) | −0.215 | 0.002 |

- **Held-out confirmation.** Sensitivity analysis showed that the number of flow patterns per step, k, drives connectivity. We fixed k = 8 in advance and tested it only on unseen seeds 10–19. Resilience rose to 0.988 and connectivity to 0.999, against 0.898 and 0.821 for Tero (both p = 0.002).
- **Rising five-stage flood with online adaptation.** HARP keeps 98.6% of demand connected on average (k = 8: 99.5%), against 93.8% for Tero, while staying at about 270 km. A cold restart reaches 99.7% only by turning the whole 1,224 km surviving graph back into tubes.
- **Against the original model**, HARP is 50 km shorter, gives better access and has more redundancy. The original reached 174 of 175 foods by step 340 and then stalled in every seed.
- **What HARP does not do.**
  - It does not beat the best conventional designs on flood resilience: a hazard-weighted Steiner tree reaches 0.988 at 275 km.
  - Demand-to-hospital flow did not improve robustness in the ablation.
  - The hazard term lowers exposure only modestly.

Full tables, ablation, sensitivity, calibration history and the testing report are in [`docs/RESULTS.md`](docs/RESULTS.md). The maths, the research gap and the limitations are in [`docs/RESEARCH.md`](docs/RESEARCH.md).

![Online adaptation during a five-stage flood](docs/screenshots/dynamic-flood.png)

## Research gap

Physarum models have already been used for:

- risk-aware evacuation routes (Nagi et al., 2020);
- relief networks under uncertainty (Kropat & Meyer-Nieberg, 2014);
- highway and supply-chain design (Zhang et al., 2015; 2017);
- living slime mould grown on maps with flooded regions (Adamatzky et al., 2013).

Our search covered web and arXiv sources and was not a systematic review. Within it, we found no work that combines all four of the following:

- a Tero-type conductance model on a real urban road graph;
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
data/fetch.py ─► data/raw (OSM, SRTM, cached)
data/build.py ─► data/processed/nanjing_network.json   (graph, terminals, flood onset, hazard)
                       │
     ┌─────────────────┼──────────────────────────┐
models/original.py  models/physarum.py      models/baselines.py
(upstream CA, unmodified) (Tero 2010 + HARP)  (Steiner, MST, Dijkstra)
     └──────────► boolean mask of road links ◄────┘
                       │
metrics.py ─► experiments.py (hash-cached runs) ─► report.py (stats, tables, figures)
                       │
api.py (FastAPI: live sessions, batch jobs, exports) ─► web/ (canvas + SVG UI)
```

```
physaroute/
├── physaroute/          Python package
│   ├── data/            fetch.py, build.py
│   ├── models/          original.py, physarum.py, baselines.py
│   ├── network.py  metrics.py  experiments.py  report.py  api.py  pipeline.py  config.py
├── web/                 index.html, css/, js/
├── data/raw/            cached OpenStreetMap and SRTM downloads (ODbL / public domain)
├── results/             runs/*.json, summary.json, report.md, table_*.csv, figures/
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

The original SlimeMould repository has no licence file, so it is not redistributed here. Clone it yourself into the project folder, where it is git-ignored. It is needed for Baseline A and for the metro-station dataset:

```bash
git clone https://github.com/MoeBuTa/SlimeMould original_slimemould
```

You can also keep it elsewhere and point to it with the `PHYSAROUTE_ORIGINAL_REPO` environment variable.

Build the processed network:

```bash
python -m physaroute.pipeline data
```

The raw OpenStreetMap and SRTM downloads are included, so this takes seconds. With `--force` it re-downloads them, which takes about 15 minutes on the public Overpass server.

## Running

```bash
python -m physaroute.pipeline serve --port 8000
```

This starts the web lab at http://127.0.0.1:8000.

```bash
python -m physaroute.pipeline test
```

This runs the pytest suite (18 tests).

```bash
python -m physaroute.pipeline experiments all --workers 8
```

This runs every experiment, reusing the stored runs.

```bash
python -m physaroute.pipeline report
```

This rebuilds `summary.json`, the CSV tables, `report.md` and the figures.

The run cache is keyed by method, seed and parameter overrides. Delete `results/runs/` to recompute from scratch (about an hour on 8–10 cores; the original model is the slowest).

### Five-minute demo

1. **Overview.** Drag the water level to about 9 m and switch between HARP, Tero 2010, Steiner and Original.
2. **Nanjing environment.** Turn on the elevation and flood-exposure layers and move the water level.
3. **Live simulation.** Press **Play**, then close roads below 8.5 m and watch the network re-route. Repeat with **Original lattice**.
4. **Algorithm lab.** Run Tero 2010 against HARP, flood both, then press **Score both networks**.
5. **Results** and **Experiments.** Browse the tables, then launch a new batch and export the runs.

## Licensing and attribution

- **Our code** (PhysaRoute source, web app, tests and documentation) is released under the [MIT licence](LICENSE). Third-party components and data are listed in [NOTICE](NOTICE).
- **[MoeBuTa/SlimeMould](https://github.com/MoeBuTa/SlimeMould)** by Wenxiao Zhang (CITS4403, The University of Western Australia, 2022) provides the baseline cellular automaton and the Nanjing metro station and line data. The repository has no licence file, so none of its code or data files are included. Users clone it from its source, and PhysaRoute imports it unmodified for academic comparison, with attribution.
- **OpenStreetMap data** in `data/raw/osm_*.json` is © OpenStreetMap contributors and available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/). Network results derived from it are shared under the same terms.
- **SRTM 90 m elevation** (NASA/USGS, public domain) was retrieved through the [OpenTopoData](https://www.opentopodata.org/) API.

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

The complete list of 24 references is in [`docs/RESEARCH.md`](docs/RESEARCH.md#8-references).

## Acknowledgements

- Wenxiao Zhang (MoeBuTa) for the original SlimeMould project and the Nanjing metro dataset.
- The OpenStreetMap contributors, the Overpass API operators, and the OpenTopoData project.
- The *Physarum* research community, whose models this project builds on.

This project was developed as an Experiential Learning project in Bioinspired Engineering.
