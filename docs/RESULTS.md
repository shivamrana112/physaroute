# Results and testing report

`physaroute.report` regenerates every table from the stored runs in `results/runs/`. The complete machine-generated tables, including every sensitivity row and every test, are in [`results/report.md`](../results/report.md). The figures are in `results/figures/`.

Notation: values are mean ± 95% t-interval over seeds. Deterministic baselines have a single run.

## Setting

| Item | Value |
| --- | --- |
| Study area | Central Nanjing, 31.885–32.145 N, 118.665–118.995 E |
| Road graph | 3,904 junctions, 6,010 links, 2,816 km of carriageway (OSM motorway → secondary) |
| Terminals | 105 metro stations (demand), 70 hospitals |
| Reference distances on full graph | mean all-pairs 14.7 km, mean station → nearest hospital 2.0 km |
| Flood levels | 24 levels from the lowest onset (1.0 m) to the 60th percentile of link onsets (SRTM datum) |
| Seeds | main 0–9, held-out 10–19, sensitivity 0–2, ablation and dynamic 0–4, original model 0–4 |

## 1. Main comparison (seeds 0–9)

| Method | Length km | Access stretch | Pair stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original SlimeMould (5 seeds) | 358.0 ± 7.2 | 1.304 ± 0.034 | 1.427 ± 0.029 | 0.439 ± 0.051 | 0.160 ± 0.010 | 0.982 ± 0.002 | 1.000 |
| Tero 2010 | 323.3 ± 10.1 | 1.173 ± 0.038 | 1.173 ± 0.015 | 0.705 ± 0.021 | 0.171 ± 0.007 | 0.920 ± 0.022 | 0.839 ± 0.024 |
| **HARP** | **305.9 ± 4.2** | **1.088 ± 0.009** | 1.253 ± 0.014 | 0.490 ± 0.035 | **0.156 ± 0.001** | **0.978 ± 0.007** | 0.986 ± 0.007 |
| Steiner tree | 274.3 | 1.105 | 1.496 | 0.000 | 0.167 | 0.983 | 1.000 |
| Hazard-weighted Steiner | 275.0 | 1.102 | 1.504 | 0.000 | 0.161 | 0.988 | 1.000 |
| Steiner + augmentation | 515.3 | 1.053 | 1.362 | 0.982 | 0.162 | 0.992 | 1.000 |
| Terminal MST | 274.3 | 1.105 | 1.496 | 0.000 | 0.167 | 0.983 | 1.000 |
| Nearest-hospital Dijkstra | 164.3 | 1.000 | n/a (disconnected) | 0.000 | 0.213 | 0.941 | 0.015 |
| All-pairs Dijkstra union | 1,538.5 | 1.000 | 1.000 | 0.990 | 0.182 | 1.000 | 1.000 |

**Paired Wilcoxon tests, HARP − Tero (n = 10, all two-sided).** HARP is better on six measures. All have p ≤ 0.006, and |r| ≥ 0.93, where r is the matched-pairs rank-biserial effect size.

| Measure | Difference | r | p |
| --- | --- | --- | --- |
| Resilience | +0.059 | 1.00 | 0.002 |
| Pairs connected | +0.147 | 1.00 | 0.002 |
| Access stretch | −0.085 | −0.96 | 0.004 |
| Exposure | −0.016 | −1.00 | 0.002 |
| Length | −17.4 km | −0.93 | 0.006 |
| Demand served | +0.051 | 1.00 | 0.002 |

HARP is worse on two:

| Measure | Difference | r | p |
| --- | --- | --- | --- |
| Fault tolerance | −0.215 | −1.00 | 0.002 |
| Pair stretch | +0.080 | 1.00 | 0.002 |

**Against the original model** (n = 5 paired seeds), HARP is shorter (−50 km), has better access stretch (−0.215) and better pair stretch (−0.178), and has higher fault tolerance (+0.085). The two models do not differ detectably on resilience. With 5 pairs, the smallest possible two-sided Wilcoxon p is 0.0625, so none of these comparisons can reach p < 0.05. We report them as consistent direction (|r| = 1.0), not significance.

**Original model behaviour.** In all 5 seeds the unmodified cellular automaton reached 174 of 175 foods by step 338–340 and then never reached the last one before the 1,500-step cap. Its `food_graph` still links all 175 foods, because the code adds an edge to each target food when it becomes the target, before it is reached.

**Runtimes.** These are wall-clock times measured while up to 10 runs shared the CPU. They are only comparable within one batch. The original model spends most of its time stalled after step 340; standalone, its first 300 steps took 54 s.

### What this means

1. **HARP improves on the canonical Tero 2010 model on the target task.** It has higher flood resilience and connectivity, better access to hospitals, lower exposure and a shorter network. The cost is fault tolerance: demand-directed flow concentrates tubes along station-to-hospital corridors and drops some of Tero's loops.
2. **HARP improves on the original repository** in length, access and redundancy. It does so with a fraction of the compute and with real flow-driven pruning, which the original code does not implement.
3. **HARP does not beat the best conventional designs on this metric.** A plain Steiner tree (274 km) already reaches 0.983 resilience, and the hazard-weighted Steiner tree reaches 0.988. Because the Steiner tree has no redundancy, its resilience comes from connecting every terminal with short paths. Most links that flood isolate the terminals beside them, which every design loses. The Steiner tree with bridge augmentation reaches 0.992 with fault tolerance 0.98, but at 515 km.
4. Among the Physarum models, HARP sits between these extremes. It has better access stretch than the Steiner tree (1.088 vs 1.105), shorter length than the augmented tree, and some loop redundancy.

## 2. Held-out confirmation (seeds 10–19)

The sensitivity study (section 4) identified k, the number of flow patterns averaged per step, as the parameter that drives connectivity. Before running anything new, we fixed a single change, k = 8, and evaluated it only on seeds 10–19.

| Method | Length km | Access stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- |
| Tero 2010 | 316.6 ± 8.1 | 1.178 ± 0.047 | 0.708 ± 0.050 | 0.151 ± 0.009 | 0.898 ± 0.023 | 0.821 ± 0.028 |
| HARP (k = 4) | 307.2 ± 5.4 | 1.081 ± 0.013 | 0.504 ± 0.045 | 0.151 ± 0.005 | 0.971 ± 0.010 | 0.977 ± 0.011 |
| **HARP k = 8** | 309.1 ± 4.8 | 1.096 ± 0.011 | 0.506 ± 0.036 | 0.153 ± 0.002 | **0.988 ± 0.002** | **0.999 ± 0.003** |

**HARP k = 8 vs Tero (n = 10).**

| Measure | Difference | p |
| --- | --- | --- |
| Resilience | +0.090 | 0.002 |
| Pairs connected | +0.178 | 0.002 |
| Access stretch | −0.082 | 0.004 |
| Fault tolerance | −0.203 | 0.002 |
| Length | −7.5 km | 0.11 (not significant) |
| Exposure | — | 0.92 (no detectable difference) |

**HARP k = 8 vs HARP k = 4 (n = 10).**

| Measure | Difference | p |
| --- | --- | --- |
| Resilience | +0.017 | 0.002 |
| Pairs connected | +0.022 | 0.008 |
| Access stretch | +0.015 (slightly worse) | 0.049 |

With k = 8, HARP's resilience equals the hazard-weighted Steiner tree's (0.988) on unseen seeds. It does so at 309 km, with loop redundancy (fault tolerance 0.51 vs 0) and better access stretch (1.096 vs 1.102).

## 3. Rising flood with online adaptation (seeds 0–4)

Models grow for 1,200 iterations. The water then rises in five stages: 3.6, 6.2, 8.8, 11.4 and 14.0 m. Each stage permanently closes the newly flooded roads and is followed by 200 iterations of adaptation. Service is the share of station demand that can reach a hospital through the network at that moment. Thick-tube service ignores the readout repair.

| Strategy | Mean service | Worst moment | Thick-tube service | Mean km during flood | Iterations to 99% thick service |
| --- | --- | --- | --- | --- | --- |
| Tero 2010 | 0.938 ± 0.009 | 0.876 ± 0.018 | 0.742 | 288 | 1.6 |
| HARP | 0.986 ± 0.004 | 0.951 ± 0.007 | 0.738 | 267 | 11.2 |
| HARP k = 8 | 0.995 ± 0.001 | 0.975 ± 0.007 | 0.739 | 271 | 10.2 |
| HARP, no re-growth kick | 0.984 ± 0.004 | 0.922 ± 0.024 | 0.748 | 266 | 10.9 |
| HARP, cold restart | 0.997 ± 0.000 | 0.971 ± 0.009 | 0.679 | **1,224** | 0.0 |
| Steiner tree (static) | 0.990 | 0.971 | 0.990 | 236 | – |
| Hazard-weighted Steiner (static) | 0.996 | 0.980 | 0.996 | 239 | – |
| Steiner re-solved every stage (oracle) | 0.996 | 0.980 | 0.996 | 239 | – |
| All-pairs Dijkstra union (static) | 1.000 | 1.000 | 1.000 | 1,310 | – |

HARP vs Tero, mean service: +0.049. HARP k = 8 vs Tero: +0.058. In both cases the per-seed direction is the same in 5 of 5 seeds, giving p = 0.0625, the minimum possible with n = 5.

### What this means

- **Adaptation versus Tero.** During the flood, HARP keeps far more demand connected than the canonical model: 98.6% against 93.8% on average, and 95.1% against 87.6% at the worst moment.
- **The re-growth kick** improves the worst moment (95.1% vs 92.2%), but it does not shorten recovery: 11.2 vs 10.9 iterations to regain 99% thick-tube service. Its benefit is a smaller dip, not faster healing.
- **Cold restart** reaches high service only by turning the entire surviving road graph back into tubes, averaging 1,224 km during the flood. That is no longer a prioritised network. Retained memory, meaning warm start with or without the kick, keeps the network at about 270 km.
- **Thick tubes alone** serve only about 74% of demand in every Physarum variant. The thinner tubes reached through the readout repair carry the rest. This is a real limitation of threshold-based Physarum networks with many terminals, and we state it rather than hide it.
- **The conventional baselines are not beaten.** Static Steiner designs already keep 99.0–99.6% of demand connected at about 237 km. Re-solving the Steiner tree after every stage gives no gain over the hazard-weighted tree in this scenario.

## 4. Sensitivity (HARP, seeds 0–2 per value)

| Parameter | Effect |
| --- | --- |
| Hazard aversion α (0 → 10) | Exposure falls from 0.167 to 0.152. Resilience is flat (0.974 → 0.973) and fault tolerance falls slightly (0.53 → 0.49). The hazard term moves the network away from low roads only marginally, because most exposed links sit next to terminals in low-lying districts and cannot be avoided. |
| Total flux I₀ (0.5 → 4) | Length rises from 276 to 362 km and fault tolerance from 0.00 to 0.74. Resilience rises from 0.953 to 0.977. This matches Tero et al. (2010), where a larger I₀ adds loops. |
| Feedback exponent μ (1.2 → 2.2) | Length falls from 459 to 292 km and fault tolerance from 0.78 to 0.37. μ = 1.2 gives the best resilience (0.990), at 459 km. |
| Flow patterns k (1 → 8) | Resilience rises from 0.912 to 0.987 and connectivity from 0.904 to 0.996, at nearly constant length (299 → 304 km). This is the strongest lever. |

## 5. Ablation (static, seeds 0–4; dynamic, seeds 0–4)

| Variant | Length km | Fault tolerance | Exposure | Resilience | Dynamic mean service |
| --- | --- | --- | --- | --- | --- |
| Full HARP | 308.1 | 0.524 | 0.155 | 0.976 | 0.986 |
| without hazard term | 308.0 | 0.525 | 0.164 | 0.974 | 0.987 |
| without demand-to-hospital flow | 327.6 | 0.671 | 0.163 | 0.982 | 0.995 |
| without multi-pattern averaging (k = 1) | 299.8 | 0.435 | 0.153 | 0.908 | 0.920 |
| without re-growth kick | – | – | – | – | 0.984 |
| cold restart | – | – | – | – | 0.997 at 1,224 km |

Findings, including the negative ones:

- **Multi-pattern averaging is the component that matters.** Removing it costs 0.068 resilience in the static test and 0.066 service in the dynamic test.
- **The hazard term** lowers exposure (0.164 → 0.155) but changes resilience by less than the seed-to-seed spread.
- **Demand-to-hospital flow did not help resilience** in our tests. Replacing it with Tero-style random pairs, while keeping k = 4, α = 3 and the kick, gives slightly higher resilience, higher fault tolerance and higher dynamic service, at about 20 km more length. Demand flow buys a shorter network that is targeted at access, with slightly better access stretch and lower exposure. It does not buy robustness. This should be weighed when choosing a configuration.
- **The re-growth kick** gives a small improvement at the worst moment of the dynamic flood.

## 6. Calibration history (kept for transparency)

These decisions were made before the main experiments, on seed 0, and are recorded so that they can be checked.

1. **Time step.** With Δt = 0.5 and 400 iterations, conductance forgot past flows within a few steps. Both Physarum models fragmented, with only 12–15% of terminal pairs connected. We changed to Δt = 0.05 and 1,200 iterations.
2. **Readout.** With threshold-only extraction, 43–58% of pairs were connected for Tero and 35–42% for HARP. We adopted the threshold-plus-repair readout through existing tubes (D ≥ 10⁻⁴) for all Physarum variants alike.
3. **One-source/all-sinks flow pattern.** We tested it for Tero and found it more fragmented than random pairs, so the Tero baseline keeps the random-pair pattern.
4. **Re-growth kick.** It was first set to 0.05, above the readout threshold. That made recovery time trivially zero for HARP. We lowered it to 0.005 and re-ran all 25 affected dynamic runs. Only the corrected numbers are reported.

## 7. Testing report

`python -m physaroute.pipeline test` runs 18 tests, all passing.

| Area | Test | What it verifies |
| --- | --- | --- |
| Geometry | `test_haversine_one_degree_latitude` | Distance function (1° ≈ 111.2 km) |
| Flood model | `test_priority_flood_onset_spill_level` | Priority flood returns the spill level for a cell behind a ridge |
| Metrics | `test_terminal_distances_match_dijkstra` | Network distances equal SciPy Dijkstra |
| Metrics | `test_bridges_and_fault_tolerance` | FT = 0 for a tree and FT = 1 for a 2-edge-connected network |
| Metrics | `test_prune_removes_dangling` | Non-terminal leaves are removed |
| Metrics | `test_stretch_is_one_on_full_graph` | Stretch definitions normalise to 1 |
| Metrics | `test_flood_service_relative_to_reference` | Service is relative to the full graph under the same flood |
| Baselines | `test_steiner_connects_all_terminals` | Steiner output is connected and within the expected length |
| Baselines | `test_augmented_steiner_has_no_avoidable_bridges` | Augmentation removes the bridges it can |
| Solver | `test_kirchhoff_conservation` | Flux conserves mass: net divergence is ±I₀ only at source and sink |
| Solver | `test_physarum_two_terminal_shortest_path` | Two terminals converge to the shortest path (μ = 1.8) |
| Solver | `test_hazard_aversion_avoids_exposed_edge` | A large α switches the route away from the exposed link |
| Solver | `test_failure_removes_edges_and_recovers` | Failed links get zero conductance, are never in the network, and service recovers |
| Solver | `test_seed_reproducibility` | Same seed gives bit-identical conductances |
| Solver | `test_readout_repair_uses_only_existing_tubes` | Repair never routes through decayed tubes |
| Data | `test_real_network_integrity` | Real graph is connected for all terminals, lengths are positive, hazards are in [0, 1] |
| Baseline A | `test_original_repository_runs_unmodified` | The cloned original code imports and steps without error |
| Reporting | `test_summary_matches_stored_runs` | Published summary means equal the means of the stored run files |

**Additional checks** carried out during development:

- **API, end to end with `curl`.**
  - Live HARP session: 25 iterations take 0.25 s. After 1,026 iterations, flooding at 9 m closed 1,589 links. Service dropped to 96.8% and recovered to 97.9% within 50 iterations.
  - Original lattice session steps.
  - Invalid model and unknown parameters return HTTP 400.
  - Path traversal on `/api/experiments/{name}` returns 404.
  - CSV, JSON and GeoJSON exports download.
  - Batch jobs start and finish.
- **Browser.** Every page was checked in the built-in browser at 1440 × 900 and 375 × 812 (mobile), with no console errors after fixes. The fixes included:
  - a stale callback after leaving the simulation page;
  - the "best value" marker on a disconnected baseline;
  - zoomed y-axes so curves near 100% can be told apart.
- **Integrity.** `git status` in `original_slimemould/` is clean (commit `7d2ad20`); the baseline code was not modified.
- **Reproducibility.** Re-running `experiments all` reuses every stored run, matched by configuration hash, and regenerates identical summary tables.
- **Known limitation of the cache.** The hash covers the method, seed and parameter overrides, not the code defaults. After changing a default in `PhysarumParams`, delete the affected files in `results/runs/`, as we did for the re-growth kick.
