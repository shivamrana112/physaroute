# Research proposal and methodology

## 1. Baseline investigation: what the original repository actually does

[MoeBuTa/SlimeMould](https://github.com/MoeBuTa/SlimeMould) (commit `7d2ad20`, Nov 2022) contains a Jupyter notebook and a `slime` package of five classes: `Cell`, `FoodCell`, `SlimeCell`, `Mould` and `Dish`.

**Lattice.** The model runs on a NumPy object array of `Cell` objects. Coordinates are metro-station longitude and latitude, shifted and multiplied by 10³, so one cell is about 0.001° (about 95 m east–west and 111 m north–south). Each food is a 2×2 block of `FoodCell` with fixed pheromone 10.

**Agents.** Each `SlimeCell` carries a pheromone value, starting at 4·(1−decay).

- Each step it chooses one of eight directions toward its current step food. A new cell is spawned in that direction when pheromone exceeds `MOVING_THRESHOLD` = 1. The parent's pheromone then decays by a factor of (1 − 1.26·decay).
- Side cells are spawned when pheromone exceeds 3.5 and the cell is within 55 lattice units of an already reached food.
- A cell bordering another cell with more pheromone gains a tenth of that neighbour's value, up to `MAX_PH` = 5.5.

**Targeting.** A "capital" cell at a random corner of the mould picks the nearest unreached food as the global target. Cells route through the food graph via `networkx.shortest_path`. The target switches when it is reached or after 5 steps with no new food.

**Network.** The network is `food_graph`. When a food is reached, an edge is added to the nearest already reached food (by Euclidean distance). The output is therefore a greedy nearest-neighbour tree over the stations in discovery order.

**What is not in the code.** The readme describes tube reinforcement, network refinement and killing off inefficient branches. None of these exists in the code:

- there is no conductance or flow variable;
- `remove_slime_cell` is never called;
- slime cells never die.

**Other observations.**

- In `get_corner_slime_cells`, the result of the recursive call is discarded, so the capital may sit on an already reached food. This does not crash.
- The initial mould loop iterates over a 2-tuple, `for x in a - 5, a + 5`. It therefore seeds 4 cells, not a 10 × 10 block.

**Metrics in the notebook.** Clustering coefficient, characteristic path length, degree probability mass function (PMF), active and inactive agent counts, coverage ratio, foods reached per step, and steps needed to connect all foods for decay ∈ {0.15, 0.2, 0.25}.

**Reproduction.** `models/original.py` runs this code unchanged on each city's terminals (137 foods in Chennai up to 268 in Delhi) on a 1/1000-degree lattice. In our runs it reached every food in Mumbai and Bengaluru, and all but one in Delhi and Chennai; experiment runs stop once 200 consecutive steps add no new food. To compare it on equal terms, every `food_graph` edge is routed along the shortest road path.

## 2. Candidate applications considered

We scored each candidate from 1 (weak) to 5 (strong) on five criteria. The scores are our judgement after the literature review in section 6.

| Domain | Real problem | Data available offline / free | Fit to Physarum mechanics | Gap after review | Feasibility in EL time | Selected |
| --- | --- | --- | --- | --- | --- | --- |
| Disaster: flood-resilient access to hospitals | Keep emergency access when roads flood | OSM roads, hospitals and metro, SRTM DEM | 5: transport network + damage response + memory | Physarum flood/evacuation work is static or uses living mould (sec. 6) | 5 | ✔ |
| Smart-city transit design | New transit links | OSM, partial GTFS for Indian metros | 5 | Heavily studied since Tero 2010 | 4 | |
| Hospital logistics | Supply delivery between hospitals | Facility data only | 3 | Few Physarum works, weak demand data | 3 | |
| Wireless sensor networks | Energy-aware routing | Synthetic only | 3 | Crowded, simulation only | 4 | |
| Supply chains | Capacitated network design | Benchmarks only | 4 | Zhang et al. 2014–2017 | 3 | |
| Irrigation / water distribution | Pipe sizing | Hanoi / two-loop benchmarks | 4 | Sugishita et al. 2021 | 2: hydraulics out of scope | |
| Power distribution | Resilient feeders | No open city feeder data | 3 | – | 2 | |
| Multi-robot paths | Path planning | Synthetic | 2 | – | 4 | |

The flood-resilient hospital access problem was chosen for five reasons:

- Indian metro cities flood repeatedly and severely, and road access to hospitals is one of the first things lost (Delhi 2023, Mumbai 2005, Chennai 2015, Hyderabad 2020, Bengaluru 2022);
- every input is open and verifiable for every city (OpenStreetMap roads, hospitals and metro; SRTM elevation);
- it exercises the behaviours the original code lacked (flow-driven reinforcement, decay, pruning, memory);
- five cities with different flood mechanisms (river, coast, lake chains) test whether a single parameter setting transfers;
- it supports measurable comparison against established graph algorithms.

**Why these five cities.** They are India's largest metro-rail cities and each has a recent, documented urban flood: the Yamuna at Delhi's Old Railway Bridge reached a record 208.66 m on 13 July 2023, beating 207.49 m from 1978; Santacruz in Mumbai recorded 944 mm of rain in 24 hours on 26 July 2005; Chennai received about 300 mm on 1 December 2015, with surplus releases from Chembarambakkam lake sending the Adyar over its banks; Hyderabad received about 192 mm on 13 October 2020 and the Musi overflowed; in Bengaluru, heavy overnight rain on 4–5 September 2022 made lakes such as Bellandur overflow onto the Outer Ring Road. Kolkata was left out to keep the compute budget within the project's limits.

**History.** An earlier version of this project used Nanjing, the city of the original SlimeMould dataset. HARP's default parameters and the k = 8 variant were chosen there. The Nanjing data and results were removed when the project moved to India, so the Indian cities are out-of-sample for every HARP parameter.

## 3. Proposal

**Title.** HARP: a hazard-aware, resilient Physarum transport model for flood-robust hospital access networks in five Indian metro cities.

**Problem statement.** Emergency planners need a road backbone that is:

- short enough to prioritise, protect and clear;
- direct enough to keep travel to hospitals short;
- redundant and placed away from flood-prone roads, so that access survives a rising river.

Minimum-length designs such as Steiner trees are fragile. Maximum-redundancy designs such as the union of all shortest paths are too large to prioritise.

**Motivation.** The Physarum plasmodium balances these goals without central control. It avoids hostile regions and reorganises after damage while retaining structural memory. Those are the properties this planning problem needs.

**Biological inspiration → mechanism.**

| Organism | Model |
| --- | --- |
| Tube conductance follows flux (Hagen–Poiseuille feedback) | Tero dynamics dD/dt = f(\|Q\|) − γD |
| Photo-avoidance / chemorepulsion | Effective tube length L′ = L(1 + α·hazard) |
| Food quality drives foraging | Demand-weighted sources, capacity-weighted hospital sinks with gravity decay |
| Oscillatory streaming averages many flow states | k flow patterns per step, mean feedback |
| Tube-diameter memory (Kramar & Alim 2021) | Warm start after damage |
| Local regrowth near wounds | One-off conductance kick near flooded links |

**System architecture.**

- A city registry (`config.CITIES`) defines each study area; a data pipeline (fetch, then build) produces one processed network file per city.
- The models (the original adapter, one Physarum engine shared by Tero and HARP, and the graph baselines) all output a boolean mask of road links.
- `metrics.py` scores any mask the same way.
- `experiments.py` caches each run by configuration hash, in a separate run store per city.
- `report.py` aggregates runs per city, then pools paired tests across cities.
- `api.py` takes a `city` parameter on every endpoint and exposes live sessions, batch jobs and exports; the canvas/SVG front end has a city switcher.

**Dataset requirements.**

- The road graph with lengths and geometry.
- Terminals: stations with demand weights and hospitals with capacity.
- An elevation grid for the hazard and flood scenarios.

All are fetched from public sources and cached in `data/raw/<city>/`.

**Expected outcomes.**

1. A network that keeps more demand connected under flooding than both the minimum-length tree and the unmodified Tero model, at a fraction of the length of the all-pairs union.
2. Faster recovery after progressive failures than restarting from scratch.
3. An honest ablation showing which mechanisms matter.

## 4. Mathematical formulation

The road graph is G = (V, E). Each link e has length L_e and flood onset level w_e. The terminals T are split into demand hubs S (weights d_s) and hospitals H (capacities c_h).

**Flow.** At each iteration, draw k flow patterns b⁽¹…ᵏ⁾ ∈ ℝ^|V|.

- **Tero:** each pattern is one random source–sink pair with ±I₀.
- **HARP:** each pattern is, with probability 0.8, a station s ~ d_s sending I₀ to the hospitals in shares ∝ c_h·exp(−‖x_s − x_h‖/λ). Otherwise (probability 0.2) it is a random hospital pair.

For each pattern, solve (BᵀGB + εI) p⁽ⁱ⁾ = b⁽ⁱ⁾ and set Q⁽ⁱ⁾ = G B p⁽ⁱ⁾, where:

- B is the edge–node incidence matrix;
- G = diag(D_e / L′_e);
- L′_e = (L_e/mean L)(1 + α h_e).

**Adaptation.**

D_e ← max(D_min, D_e + Δt [ (1/k) Σ_i f(|Q_e⁽ⁱ⁾|) − γ D_e ]), with f(Q) = Q^μ / (1 + Q^μ).

**Hazard.** A priority flood on the SRTM grid gives, for each cell, the lowest water level W at which it connects to the river through cells at or below W. A link's onset level w_e is the minimum of that value along its geometry. Its hazard is

h_e = clip((W_hi − w_e) / (W_hi − W_lo), 0, 1),

with W_lo and W_hi the 5th and 50th percentiles of w_e.

**Damage.** At water level W, the links with w_e < W fail, and their D_e is set to 0.

- **HARP (`boost`):** surviving links within r = 3 km of the failed links get D_e ← max(D_e, 0.005). This is below the 0.01 readout threshold, so a kicked link joins the network only after flow thickens it.
- **Cold restart:** all surviving links get D_e ← 1.
- **Tero (`continue`):** no change.

**Readout.** Keep the links with D_e > 0.01. Then reattach each terminal outside the main component along its minimum-resistance path (L′/D) through links with D ≥ 10⁻⁴. Finally prune non-terminal leaves.

**Metrics** for a network S ⊆ E:

- TL = Σ_{e∈S} L_e.
- AD stretch = Σ_s d_s min_h dist_S(s, h) / Σ_s d_s min_h dist_G(s, h).
- MD stretch = mean over terminal pairs of dist_S divided by mean dist_G.
- FT = 1 − (length of bridges in S) / TL.
- Exposure = Σ L_e h_e / TL.
- Service(W) = Σ_s d_s 1[s reaches H in S∖F_W] / Σ_s d_s 1[s reaches H in G∖F_W], where F_W is the set of links flooded at level W.
- Resilience index = mean of Service(W) over 24 equally spaced levels between the minimum onset and its 60th percentile.

## 5. Experimental methodology

Every experiment runs on each city's processed network (sizes in the README), with the same code and parameters in every city.

**Experiment 1: main comparison (all five cities).**

- Methods:
  - original repository (seeds 0–2);
  - Tero 2010 (seeds 0–9);
  - HARP (seeds 0–9);
  - Steiner (Mehlhorn), hazard-weighted Steiner, Steiner with bridge augmentation, terminal MST, nearest-hospital Dijkstra forest and all-pairs Dijkstra union (deterministic).
- Each network is scored with every metric and the 24-level flood stress curve.
- Paired Wilcoxon signed-rank tests compare methods across seeds within a city, and across all city × seed pairs pooled; effect sizes are matched-pairs rank-biserial.

**Experiment 2: transfer of k = 8 (all five cities).** HARP with k = 8 flow patterns per step, a setting chosen on Nanjing in the project's earlier version, is run on seeds 0–9 (static) and 0–4 (dynamic) without retuning.

**Experiment 3: sensitivity (Delhi only, to keep within the compute budget).** Using 3 seeds per value, vary one parameter at a time:

- α ∈ {0, 1, 3, 6, 10};
- k ∈ {1, 2, 4, 8}.

**Experiment 4: ablation (all five cities).** Remove one HARP component at a time, using 3 seeds per variant:

- hazard term (α = 0);
- demand flow (random pairs);
- multi-pattern averaging (k = 1);
- re-growth (plain continuation);
- or replace re-growth with a cold restart.

**Experiment 5: dynamic rising flood (all five cities, seeds 0–4).**

- Grow for 1,200 iterations.
- Then raise the water in five stages up to the 45th percentile of onset levels, closing all newly flooded roads at each stage.
- Run 200 iterations of adaptation per stage. Record service every 8 iterations, both with the readout and with thick tubes only.
- Recovery time is the number of iterations until thick-tube service returns to 99% of its level just before the stage.
- Static designs are scored at each stage without adaptation.
- Comparison baseline: a Steiner tree re-solved from scratch at every stage on the largest connected piece of the surviving graph. It knows which roads have flooded, but because it only spans the largest piece it is not an upper bound when the flood splits the road graph (as it does in Mumbai).

## 6. Literature review and research gap

| Area | Work | What it does | Limitation relative to this project |
| --- | --- | --- | --- |
| Core model | Tero et al. 2007, 2010; Bonifaci et al. 2012 | Conductance feedback; TL/MD/FT trade-off; convergence proof for shortest paths | Static design, no hazards or failures |
| Agent model | Jones 2010 | Particle-based Physarum patterns | No transport metrics on real graphs |
| Memory | Kramar & Alim 2021; Reid et al. 2012 | Tube-diameter imprint; extracellular slime memory | Biology, not engineering |
| Road networks | Adamatzky et al. 2012–2013 | Living mould on national maps, including flooding scenarios | Living mould on agar, national scale, no quantitative recovery comparison |
| Evacuation | Nagi et al. 2020; Kropat & Meyer-Nieberg 2014 | Risk-aware Physarum routing (Tokyo); relief networks under uncertainty | Static networks, no progressive failure or memory-based recovery |
| Emergency medical | Tan et al. 2023 (Wuhan) | Living slime mould linking tertiary hospitals | Physical experiment, no hazard weighting or dynamics |
| Network design | Zhang et al. 2015, 2017; Liu et al. 2015 | Gravity-demand Physarum design; supply chains; Physarum Steiner solver | No flood exposure, no online damage |
| Dynamic graphs | Zhang et al. arXiv:1311.0460; Arslan 2019 | Physarum shortest-path trees on changing weights | Single source, no hazard, no fault-tolerance benchmarking |

**Gap, stated carefully.** Our search covered web and arXiv sources and was not a systematic database review; Chinese and Japanese literature was only partly covered. Within it, we found no work that combines all of the following:

1. a Tero-type conductance model on a real urban road graph;
2. flood-exposure-weighted tube costs derived from elevation;
3. progressive flood failures with warm-start recovery from retained conductance;
4. evaluation against the original agent-based model and against Steiner, MST and Dijkstra baselines with fault-tolerance and flood-service metrics.

The individual elements exist separately. Our contribution is their integration and controlled evaluation, including a per-mechanism ablation. It is not a new optimisation algorithm with proven guarantees.

## 7. Limitations

- **Roads.** Only secondary roads and above are included, and one-way restrictions are ignored. Dual carriageways appear as parallel links, which inflates the total length of the full graph.
- **Demand.** Demand is the number of metro lines serving a station, not population or call volume. Buses and Mumbai's suburban railway, which carry most trips, are not represented.
- **Hospitals.** Indian OSM tags hundreds of small clinics as hospitals. We keep campus polygons, records with ≥ 50 beds and `emergency=yes`, merged within 800 m. This depends on how thoroughly each city is mapped, and bed tags are almost always missing, so most hospitals get weight 1.
- **Flood model.**
  - It is a connected bathtub model on a 64 × 64 SRTM grid (about 450–700 m spacing).
  - It ignores levees, drains, pumping, tides, rainfall intensity and flow timing. Floods in Mumbai, Bengaluru, Hyderabad and Chennai were mostly rain-driven, so the model ranks roads by low, hydraulically connected ground rather than reproducing events.
  - Levels are stress-test scenarios, not forecasts. SRTM heights and the Yamuna gauge are both referenced to mean sea level, but the 90 m grid is far too coarse to place a gauge level on the map exactly.
- **Readout.** The threshold-plus-repair readout is our choice. It is applied identically to every Physarum variant, and the dynamic experiment also reports threshold-only service.
- **Parameters.** α, k, λ and the boost settings were chosen on Nanjing in the earlier version and are used unchanged here; the sensitivity study is repeated on Delhi only.
- **Data access.** The data were downloaded once from public APIs and are stored in `data/raw`. Overpass results change as OSM is edited, so a fresh download will not match exactly.
- **Original baseline.** The original model works in Euclidean lattice space. Routing its edges along roads is our adaptation, needed to score it on the same graph.

## 8. References

1. Nakagaki, T., Yamada, H., Tóth, Á. (2000). Maze-solving by an amoeboid organism. *Nature* 407, 470. https://doi.org/10.1038/35035159
2. Tero, A., Kobayashi, R., Nakagaki, T. (2007). A mathematical model for adaptive transport network in path finding by true slime mold. *J. Theor. Biol.* 244, 553–564. https://doi.org/10.1016/j.jtbi.2006.07.015
3. Tero, A. et al. (2010). Rules for biologically inspired adaptive network design. *Science* 327, 439–442. https://doi.org/10.1126/science.1177894
4. Jones, J. (2010). Characteristics of pattern formation and evolution in approximations of Physarum transport networks. *Artificial Life* 16(2), 127–153. https://doi.org/10.1162/artl.2010.16.2.16202
5. Bonifaci, V., Mehlhorn, K., Varma, G. (2012). Physarum can compute shortest paths. *J. Theor. Biol.* 309, 121–133. https://doi.org/10.1016/j.jtbi.2012.06.017
6. Adamatzky, A. (2010). *Physarum Machines: Computers from Slime Mould*. World Scientific. https://doi.org/10.1142/7968
7. Adamatzky, A. et al. (2013). Are motorways rational from slime mould's point of view? *IJPEDS* 28(3), 230–248. https://doi.org/10.1080/17445760.2012.685884
8. Adamatzky, A., Lees, M., Sloot, P. (2013). Bio-development of motorway networks in the Netherlands: a slime mould approach. *Advances in Complex Systems* 16. arXiv:1209.2974
9. Kramar, M., Alim, K. (2021). Encoding memory in tube diameter hierarchy of living flow network. *PNAS* 118(10), e2007815118. https://doi.org/10.1073/pnas.2007815118
10. Reid, C. R. et al. (2012). Slime mold uses an externalized spatial "memory" to navigate in complex environments. *PNAS* 109(43), 17490–17494. https://doi.org/10.1073/pnas.1215037109
11. Liu, L. et al. (2015). Physarum optimization: a biology-inspired algorithm for the Steiner tree problem in networks. *IEEE Trans. Computers* 64(3), 818–832. https://doi.org/10.1109/TC.2013.229
12. Nagi, Y., Abe, S., Yamamoto, K. (2020). Method for deriving evacuation routes considering disaster risk. *J. Information Processing* 28, 1065–1072. https://doi.org/10.2197/ipsjjip.28.1065
13. Kropat, E., Meyer-Nieberg, S. (2014). Slime mold inspired evolving networks under uncertainty (SLIMO). *HICSS 2014*, 1153–1161.
14. Zhang, X. et al. (2015). A biologically inspired network design model. *Sci. Rep.* 5, 10794. https://doi.org/10.1038/srep10794
15. Zhang, X. et al. (2017). Physarum solver: a bio-inspired method for sustainable supply chain network design problem. *Ann. Oper. Res.* 254, 533–552. https://doi.org/10.1007/s10479-017-2410-x
16. Tan, G. et al. (2023). Biomimetic method of emergency life channel urban planning in Wuhan using slime mold networks. *Heliyon* 9, e17042. https://doi.org/10.1016/j.heliyon.2023.e17042
17. Zhang, M. et al. (2014). P-bRS: a Physarum-based routing scheme for wireless sensor networks. *Sci. World J.* 2014, 531032. https://doi.org/10.1155/2014/531032
18. Sugishita, K. et al. (2021). A growth model for water distribution networks with loops. *Proc. R. Soc. A* 477, 20210528. https://doi.org/10.1098/rspa.2021.0528
19. Barnes, R., Lehman, C., Mulla, D. (2014). Priority-flood: an optimal depression-filling and watershed-labeling algorithm for digital elevation models. *Computers & Geosciences* 62, 117–127. https://doi.org/10.1016/j.cageo.2013.04.024
20. Kasmalkar, I. et al. (2024). Flow-tub model: a modified bathtub flood model with hydraulic connectivity and path-based attenuation. *MethodsX* 12, 102524. https://doi.org/10.1016/j.mex.2023.102524
21. Williams, L. L., Lück-Vogel, M. (2020). Comparative assessment of the GIS based bathtub model and an enhanced bathtub model for coastal inundation. *J. Coastal Conservation* 24, 23. https://doi.org/10.1007/s11852-020-00735-x
22. Mehlhorn, K. (1988). A faster approximation algorithm for the Steiner problem in graphs. *Inf. Process. Lett.* 27(3), 125–128. https://doi.org/10.1016/0020-0190(88)90066-X
23. Zhang, W. (2022). SlimeMould, CITS4403 project. https://github.com/MoeBuTa/SlimeMould
24. Outlook India / PTI (August 2023). Yamuna recedes after crossing danger mark in Delhi (record 208.66 m on 13 July 2023). https://www.outlookindia.com/national/yamuna-recedes-after-crossing-danger-mark-in-delhi-news-310935
25. Scroll.in (13 July 2023). Yamuna swells to highest-ever level in Delhi (previous record 207.49 m, 1978, per the Central Water Commission). https://scroll.in/latest/1052504/
26. NOAA NCEI (July 2005). Global hazards and significant events: 944 mm of rain in Mumbai on 26 July 2005. https://www.ncei.noaa.gov/sotc/hazards/200507
27. Comptroller and Auditor General of India (2017). Report No. 4 of 2017: Performance audit of flood management and response in Chennai (executive summary). https://cag.gov.in/uploads/download_audit_report/2016/Executive_summary_of_Report_No_4_of_2017_-_Performance_Audit_of_Flood_Management_and_Response_in_Chennai_.pdf
28. Down To Earth (December 2015). Chennai apart (about 300 mm of rain on 1 December 2015). https://www.downtoearth.org.in/news/chennai-apart-52265
29. Singh, G. P., Khole, M., Shinde, A., Bhandari, S. (2024). A study of extreme rainfall events and urban flooding over Hyderabad, October 2020. *Mausam* 75(2), 443–460. https://doi.org/10.54302/mausam.v75i2.6047
30. Prasad, S. (7 September 2022). Bengaluru floods: City's stormwater drains are not good enough & government has known it for long. *Down To Earth*. https://www.downtoearth.org.in/climate-change/bengaluru-floods-city-s-stormwater-drains-are-not-good-enough-government-has-known-it-for-long-84800
