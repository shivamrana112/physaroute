# Results and testing report

`physaroute.report` regenerates every number in this document from the 427 stored runs in `results/<city>/runs/`. The cross-city summary is [`results/summary.json`](../results/summary.json) and [`results/report.md`](../results/report.md); each city has its own `results/<city>/summary.json`, `report.md`, `table_*.csv` and `figures/`. The cross-city figure is [`results/figures/cities_comparison.png`](../results/figures/cities_comparison.png).

Notation: values are mean ± 95% t-interval over seeds. Deterministic baselines have a single run. "Pairs where second is higher / lower" counts city × seed pairs; for length, stretch and exposure a lower value is better, so "lower" is the favourable direction there.

![Cross-city comparison](../results/figures/cities_comparison.png)

## Setting

| Item | Value |
| --- | --- |
| Study areas | Delhi 28.50–28.76 N, 77.05–77.34 E; Mumbai 18.89–19.28 N, 72.79–73.00 E; Bengaluru 12.85–13.10 N, 77.47–77.75 E; Hyderabad 17.30–17.53 N, 78.34–78.60 E; Chennai 12.93–13.17 N, 80.15–80.32 E |
| Road graphs | OSM motorway → secondary, largest connected component; network sizes are in the README |
| Terminals | OSM metro, light-rail and monorail stations (demand) and OSM hospitals filtered to likely major hospitals |
| Flood levels | 24 static levels per city, from the lowest link onset to the 60th percentile of onsets (SRTM heights above mean sea level); 5 stages in the dynamic experiment |
| Seeds | Tero and HARP 0–9 (main and k = 8); original model 0–2; dynamic 0–4; ablation 0–2; sensitivity 0–2, Delhi only |
| HARP parameters | Fixed before any Indian data was used (chosen on Nanjing in the project's earlier version) and not retuned per city |

## 1. Main comparison

### Delhi

| Method | n | Length km | Access stretch | Pair stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 3 | 425.7 ± 9.2 | 1.249 ± 0.197 | 1.622 ± 0.084 | 0.271 ± 0.022 | 0.242 ± 0.010 | 0.972 ± 0.002 | 1.000 ± 0.000 |
| Tero 2010 | 10 | 364.4 ± 8.7 | 1.109 ± 0.025 | 1.176 ± 0.014 | 0.723 ± 0.043 | 0.261 ± 0.005 | 0.839 ± 0.025 | 0.732 ± 0.032 |
| **HARP** | 10 | 354.7 ± 7.5 | 1.071 ± 0.017 | 1.279 ± 0.017 | 0.522 ± 0.035 | 0.256 ± 0.004 | 0.907 ± 0.009 | 0.887 ± 0.016 |
| Steiner tree | 1 | 333.2 | 1.136 | 1.995 | 0.000 | 0.260 | 0.968 | 1.000 |
| Hazard-weighted Steiner | 1 | 337.5 | 1.112 | 1.956 | 0.000 | 0.240 | 0.979 | 1.000 |
| Steiner + augmentation | 1 | 597.5 | 1.053 | 1.405 | 0.991 | 0.253 | 0.982 | 1.000 |
| Terminal MST | 1 | 333.2 | 1.136 | 1.995 | 0.000 | 0.260 | 0.968 | 1.000 |
| Nearest-hospital Dijkstra | 1 | 239.8 | 1.000 | n/a (disconnected) | 0.000 | 0.278 | 0.955 | 0.013 |
| All-pairs Dijkstra union | 1 | 1332.2 | 1.000 | 1.000 | 0.988 | 0.276 | 0.997 | 1.000 |
| HARP, k = 8 | 10 | 356.5 ± 4.9 | 1.080 ± 0.015 | 1.284 ± 0.014 | 0.479 ± 0.025 | 0.256 ± 0.005 | 0.953 ± 0.005 | 0.961 ± 0.009 |

### Mumbai

| Method | n | Length km | Access stretch | Pair stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 3 | 302.2 ± 6.2 | 1.125 ± 0.013 | 1.515 ± 0.079 | 0.285 ± 0.046 | 0.304 ± 0.021 | 0.954 ± 0.002 | 1.000 ± 0.000 |
| Tero 2010 | 10 | 288.0 ± 4.6 | 1.220 ± 0.057 | 1.095 ± 0.011 | 0.759 ± 0.030 | 0.299 ± 0.009 | 0.904 ± 0.015 | 0.815 ± 0.026 |
| **HARP** | 10 | 281.8 ± 3.7 | 1.182 ± 0.017 | 1.166 ± 0.008 | 0.379 ± 0.023 | 0.209 ± 0.007 | 0.974 ± 0.008 | 0.983 ± 0.009 |
| Steiner tree | 1 | 248.5 | 1.111 | 2.253 | 0.000 | 0.282 | 0.953 | 1.000 |
| Hazard-weighted Steiner | 1 | 258.2 | 1.124 | 1.529 | 0.000 | 0.215 | 0.985 | 1.000 |
| Steiner + augmentation | 1 | 423.6 | 1.066 | 1.436 | 0.996 | 0.326 | 0.976 | 1.000 |
| Terminal MST | 1 | 248.5 | 1.111 | 2.253 | 0.000 | 0.282 | 0.953 | 1.000 |
| Nearest-hospital Dijkstra | 1 | 106.9 | 1.000 | n/a (disconnected) | 0.000 | 0.240 | 0.904 | 0.010 |
| All-pairs Dijkstra union | 1 | 902.9 | 1.000 | 1.000 | 0.989 | 0.299 | 1.000 | 1.000 |
| HARP, k = 8 | 10 | 280.0 ± 2.7 | 1.165 ± 0.017 | 1.160 ± 0.003 | 0.364 ± 0.024 | 0.206 ± 0.004 | 0.987 ± 0.003 | 0.999 ± 0.002 |

### Bengaluru

| Method | n | Length km | Access stretch | Pair stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 3 | 382.1 ± 8.1 | 1.056 ± 0.031 | 1.529 ± 0.101 | 0.318 ± 0.049 | 0.115 ± 0.008 | 0.991 ± 0.001 | 1.000 ± 0.000 |
| Tero 2010 | 10 | 348.6 ± 8.7 | 1.062 ± 0.093 | 1.170 ± 0.016 | 0.630 ± 0.041 | 0.113 ± 0.011 | 0.894 ± 0.024 | 0.766 ± 0.024 |
| **HARP** | 10 | 343.2 ± 5.4 | 1.051 ± 0.017 | 1.277 ± 0.024 | 0.247 ± 0.072 | 0.111 ± 0.003 | 0.986 ± 0.007 | 0.985 ± 0.008 |
| Steiner tree | 1 | 319.5 | 1.041 | 1.538 | 0.000 | 0.114 | 0.994 | 1.000 |
| Hazard-weighted Steiner | 1 | 318.4 | 1.038 | 1.485 | 0.000 | 0.113 | 0.996 | 1.000 |
| Steiner + augmentation | 1 | 609.3 | 1.023 | 1.293 | 0.954 | 0.120 | 0.998 | 1.000 |
| Terminal MST | 1 | 319.5 | 1.041 | 1.538 | 0.000 | 0.114 | 0.994 | 1.000 |
| Nearest-hospital Dijkstra | 1 | 93.7 | 1.000 | n/a (disconnected) | 0.000 | 0.237 | 0.980 | 0.006 |
| All-pairs Dijkstra union | 1 | 1096.7 | 1.000 | 1.000 | 0.965 | 0.160 | 1.000 | 1.000 |
| HARP, k = 8 | 10 | 340.3 ± 3.2 | 1.054 ± 0.007 | 1.313 ± 0.018 | 0.179 ± 0.042 | 0.113 ± 0.002 | 0.996 ± 0.001 | 0.996 ± 0.003 |

### Hyderabad

| Method | n | Length km | Access stretch | Pair stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 3 | 223.9 ± 14.8 | 1.050 ± 0.011 | 1.456 ± 0.008 | 0.543 ± 0.044 | 0.361 ± 0.042 | 0.986 ± 0.003 | 0.986 ± 0.060 |
| Tero 2010 | 10 | 226.1 ± 7.5 | 1.117 ± 0.030 | 1.148 ± 0.015 | 0.740 ± 0.065 | 0.338 ± 0.012 | 0.976 ± 0.011 | 0.908 ± 0.017 |
| **HARP** | 10 | 207.2 ± 3.1 | 1.051 ± 0.012 | 1.221 ± 0.007 | 0.376 ± 0.051 | 0.302 ± 0.004 | 0.998 ± 0.001 | 1.000 ± 0.000 |
| Steiner tree | 1 | 186.0 | 1.023 | 1.374 | 0.000 | 0.347 | 0.998 | 1.000 |
| Hazard-weighted Steiner | 1 | 194.1 | 1.030 | 1.450 | 0.000 | 0.298 | 0.996 | 1.000 |
| Steiner + augmentation | 1 | 356.5 | 1.020 | 1.202 | 0.992 | 0.298 | 0.999 | 1.000 |
| Terminal MST | 1 | 186.0 | 1.023 | 1.374 | 0.000 | 0.347 | 0.998 | 1.000 |
| Nearest-hospital Dijkstra | 1 | 62.6 | 1.000 | n/a (disconnected) | 0.000 | 0.414 | 0.967 | 0.010 |
| All-pairs Dijkstra union | 1 | 737.6 | 1.000 | 1.000 | 0.991 | 0.310 | 1.000 | 1.000 |
| HARP, k = 8 | 10 | 204.1 ± 3.9 | 1.042 ± 0.011 | 1.224 ± 0.009 | 0.332 ± 0.025 | 0.299 ± 0.004 | 0.998 ± 0.001 | 1.000 ± 0.000 |

### Chennai

| Method | n | Length km | Access stretch | Pair stretch | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original SlimeMould | 3 | 205.6 ± 8.8 | 1.093 ± 0.118 | 1.493 ± 0.160 | 0.309 ± 0.121 | 0.207 ± 0.002 | 0.988 ± 0.000 | 1.000 ± 0.000 |
| Tero 2010 | 10 | 202.3 ± 3.3 | 1.046 ± 0.030 | 1.146 ± 0.017 | 0.769 ± 0.024 | 0.274 ± 0.009 | 0.929 ± 0.028 | 0.865 ± 0.029 |
| **HARP** | 10 | 185.0 ± 2.0 | 1.065 ± 0.024 | 1.223 ± 0.016 | 0.399 ± 0.029 | 0.199 ± 0.004 | 0.996 ± 0.003 | 0.996 ± 0.005 |
| Steiner tree | 1 | 167.4 | 1.047 | 1.619 | 0.000 | 0.229 | 0.993 | 1.000 |
| Hazard-weighted Steiner | 1 | 170.0 | 1.044 | 1.557 | 0.000 | 0.201 | 0.996 | 1.000 |
| Steiner + augmentation | 1 | 303.1 | 1.031 | 1.306 | 0.980 | 0.269 | 0.995 | 1.000 |
| Terminal MST | 1 | 167.4 | 1.047 | 1.619 | 0.000 | 0.229 | 0.993 | 1.000 |
| Nearest-hospital Dijkstra | 1 | 80.6 | 1.000 | n/a (disconnected) | 0.000 | 0.121 | 0.984 | 0.020 |
| All-pairs Dijkstra union | 1 | 598.8 | 1.000 | 1.000 | 0.984 | 0.273 | 0.999 | 1.000 |
| HARP, k = 8 | 10 | 186.1 ± 2.5 | 1.041 ± 0.020 | 1.225 ± 0.007 | 0.425 ± 0.044 | 0.201 ± 0.004 | 0.998 ± 0.000 | 1.000 ± 0.000 |

**Pooled paired tests over the 50 city × seed pairs (two-sided Wilcoxon signed-rank).**

| Comparison | Measure | Mean difference (second − first) | Pairs where second is higher / lower | p |
| --- | --- | --- | --- | --- |
| HARP vs Tero | resilience_index | +0.0637 | 50 / 0 | 1.8e-15 |
| HARP vs Tero | terminal_connectivity | +0.1530 | 50 / 0 | 7.5e-10 |
| HARP vs Tero | demand_served | +0.0577 | 47 / 0 | 2.4e-09 |
| HARP vs Tero | TL_km | -11.5070 | 11 / 39 | 2e-07 |
| HARP vs Tero | AD_stretch | -0.0269 | 14 / 36 | 0.0091 |
| HARP vs Tero | MD_stretch | +0.0863 | 50 / 0 | 1.8e-15 |
| HARP vs Tero | FT_length | -0.3396 | 0 / 50 | 1.8e-15 |
| HARP vs Tero | hazard_exposure | -0.0417 | 5 / 45 | 8e-10 |
| HARP vs Tero | runtime_s | +0.2705 | 40 / 10 | 0.00023 |
| HARP k = 8 vs Tero | resilience_index | +0.0782 | 50 / 0 | 1.8e-15 |
| HARP k = 8 vs Tero | terminal_connectivity | +0.1740 | 50 / 0 | 7.5e-10 |
| HARP k = 8 vs Tero | demand_served | +0.0737 | 47 / 0 | 2.4e-09 |
| HARP k = 8 vs Tero | TL_km | -12.4669 | 8 / 42 | 8.9e-10 |
| HARP k = 8 vs Tero | AD_stretch | -0.0346 | 15 / 35 | 0.0017 |
| HARP k = 8 vs Tero | MD_stretch | +0.0943 | 50 / 0 | 1.8e-15 |
| HARP k = 8 vs Tero | FT_length | -0.3686 | 0 / 50 | 1.8e-15 |
| HARP k = 8 vs Tero | hazard_exposure | -0.0420 | 9 / 41 | 1.9e-09 |
| HARP k = 8 vs Tero | runtime_s | +0.8380 | 46 / 4 | 1.5e-07 |
| HARP k = 8 vs HARP | resilience_index | +0.0144 | 32 / 10 | 9.8e-06 |
| HARP k = 8 vs HARP | terminal_connectivity | +0.0210 | 28 / 2 | 5.1e-06 |
| HARP k = 8 vs HARP | demand_served | +0.0160 | 27 / 1 | 4.1e-06 |
| HARP k = 8 vs HARP | TL_km | -0.9600 | 23 / 27 | 0.31 |
| HARP k = 8 vs HARP | AD_stretch | -0.0078 | 17 / 33 | 0.055 |
| HARP k = 8 vs HARP | MD_stretch | +0.0080 | 28 / 22 | 0.12 |
| HARP k = 8 vs HARP | FT_length | -0.0290 | 20 / 30 | 0.02 |
| HARP k = 8 vs HARP | hazard_exposure | -0.0003 | 22 / 28 | 0.72 |
| HARP k = 8 vs HARP | runtime_s | +0.5674 | 45 / 5 | 9.8e-09 |
| harp_full_vs_tero | rising-flood mean service | +0.0472 | 25 / 0 | 6e-08 |
| harp_k8_vs_tero | rising-flood mean service | +0.0575 | 25 / 0 | 6e-08 |

### What this means

1. **HARP improves on the canonical Tero 2010 model on the target task in all five cities.** Its resilience is higher in all 50 pairs, it connects more terminal pairs in all 50, its network is shorter in 39 and less flood-exposed in 45. Access stretch is lower in 36 of 50 (p = 0.009).
2. **The cost is redundancy and detours.** HARP's fault tolerance is lower than Tero's in all 50 pairs (mean −0.340) and its pair stretch is higher in all 50 (+0.086). Demand-directed flow concentrates tubes along station-to-hospital corridors and drops Tero's loops.
3. **HARP does not beat the Steiner baselines on resilience.** The best Steiner variant is ahead of HARP in Delhi (0.982 against 0.907), Mumbai (0.986 against 0.974), Bengaluru (0.998 against 0.986) and Hyderabad (0.999 against 0.998); only in Chennai is HARP level or slightly ahead (0.996). The plain Steiner tree connects all terminal pairs at 18–33 km less length than HARP. HARP's shortfall comes mostly from terminals it never connects: in Delhi only 88.7% of terminal pairs are linked.
4. **What HARP does offer over the trees** is loop redundancy (fault tolerance 0.247–0.522, against 0 for every tree) at 18–33 km more length than a Steiner tree, against 136–290 km more for the bridge-augmented tree.
5. **Delhi is the hardest city for every Physarum model.** It has the most terminals (183 stations, 85 hospitals) and the lowest Tero and HARP connectivity. With k = 8, HARP reaches 0.953 resilience and 0.961 connectivity there, still below the Steiner variants.
6. **k = 8 transfers.** It was chosen on Nanjing before the Indian data existed. Pooled over the five cities it raises resilience by 0.014 (p = 1 × 10⁻⁵) and connectivity by 0.021 (p = 5 × 10⁻⁶) over k = 4, at a small cost in fault tolerance (−0.029, p = 0.02) and about half a second more runtime.

**Original model behaviour (seeds 0–2).** In Mumbai and Bengaluru the unmodified cellular automaton reached every food (193 and 212) by steps 313 and 291. In Delhi it reached 267 of 268 foods and in Chennai 136 of 137; in Hyderabad two seeds reached all 143 and one reached 139. Experiment runs stop once 200 consecutive steps add no new food, and the runs that did not reach every food ended that way. With three seeds per city no paired test is reported. HARP is shorter than the original in every city (by 17–71 km); the original is more resilient in Delhi (0.972 against 0.907) and Bengaluru (0.991 against 0.986), and HARP is more resilient in Mumbai, Hyderabad and Chennai.

**Runtimes.** These are wall-clock times measured while up to 15 runs shared the CPU, so they are only comparable within one batch.

## 2. Rising flood with online adaptation (seeds 0–4)

Models grow for 1,200 iterations. The water then rises in five stages, each closing the newly flooded roads for good and followed by 200 iterations of adaptation. Service is the share of demand that can reach a hospital through the network, relative to what the surviving full road graph could still serve. Thick-tube service ignores the readout repair.

### Delhi: water levels 201.7, 205.5, 209.2, 213.0, 216.7 m

| Strategy | n | Mean service | Worst moment | Thick-tube service | Mean km during flood | Mean iterations to 99% thick service |
| --- | --- | --- | --- | --- | --- | --- |
| Tero 2010 | 5 | 0.875 ± 0.005 | 0.802 ± 0.018 | 0.618 | 289.2 | 7.7 |
| **HARP** | 5 | 0.945 ± 0.005 | 0.893 ± 0.019 | 0.531 | 279.6 | 1.9 |
| HARP k = 8 | 5 | 0.981 ± 0.002 | 0.954 ± 0.006 | 0.516 | 283.2 | 2.2 |
| HARP, no re-growth kick | 3 | 0.936 ± 0.010 | 0.867 ± 0.070 | 0.541 | 278.1 | 0.5 |
| HARP, cold restart | 3 | 0.994 ± 0.001 | 0.950 ± 0.013 | 0.666 | 876.3 | 0.0 |
| Steiner tree (static) | 1 | 0.975 | 0.944 | 0.975 | 255.6 | – |
| Hazard-weighted Steiner (static) | 1 | 0.985 | 0.952 | 0.985 | 264.5 | – |
| Steiner + augmentation (static) | 1 | 0.981 | 0.960 | 0.981 | 462.2 | – |
| Steiner re-solved each stage | 1 | 0.992 | 0.968 | 0.992 | 262.6 | – |
| All-pairs Dijkstra union (static) | 1 | 0.998 | 0.990 | 0.998 | 999.1 | – |

### Mumbai: water levels 0.5, 2.6, 4.8, 7.0, 9.2 m

| Strategy | n | Mean service | Worst moment | Thick-tube service | Mean km during flood | Mean iterations to 99% thick service |
| --- | --- | --- | --- | --- | --- | --- |
| Tero 2010 | 5 | 0.789 ± 0.006 | 0.611 ± 0.020 | 0.624 | 205.3 | 5.8 |
| **HARP** | 5 | 0.814 ± 0.002 | 0.654 ± 0.008 | 0.533 | 199.6 | 0.0 |
| HARP k = 8 | 5 | 0.822 ± 0.001 | 0.659 ± 0.000 | 0.537 | 198.5 | 0.0 |
| HARP, no re-growth kick | 3 | 0.812 ± 0.005 | 0.632 ± 0.025 | 0.565 | 201.2 | 0.0 |
| HARP, cold restart | 3 | 0.901 ± 0.000 | 0.659 ± 0.000 | 0.687 | 628.1 | 0.0 |
| Steiner tree (static) | 1 | 0.956 | 0.879 | 0.956 | 197.6 | – |
| Hazard-weighted Steiner (static) | 1 | 0.989 | 0.966 | 0.989 | 216.9 | – |
| Steiner + augmentation (static) | 1 | 0.972 | 0.931 | 0.972 | 321.9 | – |
| Steiner re-solved each stage | 1 | 0.817 | 0.659 | 0.817 | 178.1 | – |
| All-pairs Dijkstra union (static) | 1 | 1.000 | 1.000 | 1.000 | 698.0 | – |

### Bengaluru: water levels 804.4, 829.8, 855.2, 880.6, 906.0 m

| Strategy | n | Mean service | Worst moment | Thick-tube service | Mean km during flood | Mean iterations to 99% thick service |
| --- | --- | --- | --- | --- | --- | --- |
| Tero 2010 | 5 | 0.901 ± 0.015 | 0.821 ± 0.023 | 0.674 | 314.9 | 1.3 |
| **HARP** | 5 | 0.994 ± 0.000 | 0.970 ± 0.009 | 0.756 | 305.4 | 6.1 |
| HARP k = 8 | 5 | 0.997 ± 0.000 | 0.983 ± 0.008 | 0.775 | 303.6 | 4.5 |
| HARP, no re-growth kick | 3 | 0.993 ± 0.001 | 0.955 ± 0.023 | 0.766 | 305.0 | 1.1 |
| HARP, cold restart | 3 | 0.998 ± 0.000 | 0.986 ± 0.000 | 0.790 | 875.1 | 0.0 |
| Steiner tree (static) | 1 | 0.990 | 0.964 | 0.990 | 286.8 | – |
| Hazard-weighted Steiner (static) | 1 | 0.993 | 0.964 | 0.993 | 286.9 | – |
| Steiner + augmentation (static) | 1 | 0.990 | 0.964 | 0.990 | 544.5 | – |
| Steiner re-solved each stage | 1 | 0.997 | 0.986 | 0.997 | 287.7 | – |
| All-pairs Dijkstra union (static) | 1 | 1.000 | 1.000 | 1.000 | 947.0 | – |

### Hyderabad: water levels 483.3, 495.4, 507.5, 519.6, 531.7 m

| Strategy | n | Mean service | Worst moment | Thick-tube service | Mean km during flood | Mean iterations to 99% thick service |
| --- | --- | --- | --- | --- | --- | --- |
| Tero 2010 | 5 | 0.968 ± 0.004 | 0.893 ± 0.039 | 0.872 | 187.3 | 4.3 |
| **HARP** | 5 | 0.985 ± 0.001 | 0.939 ± 0.000 | 0.915 | 166.8 | 5.8 |
| HARP k = 8 | 5 | 0.985 ± 0.000 | 0.939 ± 0.000 | 0.939 | 168.0 | 4.9 |
| HARP, no re-growth kick | 3 | 0.984 ± 0.000 | 0.924 ± 0.033 | 0.919 | 166.3 | 2.3 |
| HARP, cold restart | 3 | 0.991 ± 0.000 | 0.939 ± 0.000 | 0.917 | 627.5 | 0.0 |
| Steiner tree (static) | 1 | 0.990 | 0.970 | 0.990 | 138.2 | – |
| Hazard-weighted Steiner (static) | 1 | 0.994 | 0.970 | 0.994 | 150.5 | – |
| Steiner + augmentation (static) | 1 | 0.994 | 0.970 | 0.994 | 275.4 | – |
| Steiner re-solved each stage | 1 | 0.984 | 0.939 | 0.984 | 151.0 | – |
| All-pairs Dijkstra union (static) | 1 | 1.000 | 1.000 | 1.000 | 564.1 | – |

### Chennai: water levels 2.0, 4.2, 6.4, 8.6, 10.8 m

| Strategy | n | Mean service | Worst moment | Thick-tube service | Mean km during flood | Mean iterations to 99% thick service |
| --- | --- | --- | --- | --- | --- | --- |
| Tero 2010 | 5 | 0.948 ± 0.005 | 0.863 ± 0.030 | 0.795 | 157.2 | 2.2 |
| **HARP** | 5 | 0.980 ± 0.002 | 0.913 ± 0.007 | 0.769 | 152.0 | 0.0 |
| HARP k = 8 | 5 | 0.984 ± 0.001 | 0.925 ± 0.007 | 0.774 | 153.4 | 1.3 |
| HARP, no re-growth kick | 3 | 0.979 ± 0.004 | 0.916 ± 0.000 | 0.772 | 151.4 | 0.0 |
| HARP, cold restart | 3 | 0.991 ± 0.000 | 0.928 ± 0.000 | 0.858 | 448.3 | 0.0 |
| Steiner tree (static) | 1 | 1.000 | 1.000 | 1.000 | 137.9 | – |
| Hazard-weighted Steiner (static) | 1 | 1.000 | 1.000 | 1.000 | 143.7 | – |
| Steiner + augmentation (static) | 1 | 1.000 | 1.000 | 1.000 | 239.3 | – |
| Steiner re-solved each stage | 1 | 0.983 | 0.928 | 0.983 | 137.6 | – |
| All-pairs Dijkstra union (static) | 1 | 1.000 | 1.000 | 1.000 | 473.2 | – |

Pooled over all five cities (25 city × seed pairs), HARP's mean service is higher than Tero's in all 25 (+0.047, p = 6 × 10⁻⁸), and HARP k = 8 in all 25 (+0.058, p = 6 × 10⁻⁸). Within one city n = 5, so the smallest possible two-sided p is 0.0625, and every city reaches it for both comparisons.

### What this means

- **Adaptation versus Tero.** HARP keeps more demand connected than the canonical model in every city, from +0.016 in Hyderabad to +0.094 in Bengaluru.
- **Fixed Steiner designs are still better in four of five cities.** Only in Bengaluru does HARP (0.994) beat the static Steiner trees (0.990–0.993). In Chennai every static tree keeps 1.000 against HARP's 0.980.
- **Mumbai exposes a limitation of every adaptive strategy.** Tero, HARP, HARP k = 8, the cold restart and the Steiner tree re-solved at each stage all bottom out at about the same worst-moment service (0.611–0.659), while the fixed hazard-weighted Steiner tree keeps 0.966. The flood splits Mumbai's road graph into many separate pieces. The adaptive strategies, and our re-solved Steiner tree, only keep the largest surviving piece connected, while trees built on the intact graph still link stations to hospitals inside the smaller pieces. The same effect, smaller, gives the identical worst-moment values (0.939) of HARP, k = 8, the cold restart and the re-solved Steiner tree in Hyderabad.
- **The re-growth kick** gives a small improvement at the worst moment in four of five cities (Delhi 0.893 against 0.867, Mumbai 0.654 against 0.632, Bengaluru 0.970 against 0.955, Hyderabad 0.939 against 0.924; Chennai 0.913 against 0.916). It does not shorten recovery.
- **A cold restart** reaches the highest Physarum service only by turning most of the surviving road graph back into tubes: 448–876 km during the flood, 2.9 to 3.8 times HARP's network.
- **Thick tubes alone** serve 0.53–0.92 of demand for HARP, depending on the city. The thinner tubes reached through the readout repair carry the rest, which is a real limitation of threshold-based Physarum networks with many terminals.

## 3. Sensitivity (HARP, Delhi, seeds 0–2 per value)

| Parameter | Value | Length km | Fault tolerance | Exposure | Resilience | Pairs connected |
| --- | --- | --- | --- | --- | --- | --- |
| alpha_hazard | 0.0 | 352.2 | 0.567 | 0.268 | 0.898 | 0.884 |
| alpha_hazard | 1.0 | 347.6 | 0.532 | 0.260 | 0.898 | 0.877 |
| alpha_hazard | 3.0 | 351.0 | 0.518 | 0.257 | 0.896 | 0.875 |
| alpha_hazard | 6.0 | 351.2 | 0.514 | 0.248 | 0.900 | 0.875 |
| alpha_hazard | 10.0 | 349.5 | 0.490 | 0.249 | 0.895 | 0.865 |
| k_sources | 1 | 323.6 | 0.509 | 0.241 | 0.749 | 0.664 |
| k_sources | 2 | 341.6 | 0.486 | 0.250 | 0.830 | 0.784 |
| k_sources | 4 | 351.0 | 0.518 | 0.257 | 0.896 | 0.875 |
| k_sources | 8 | 349.8 | 0.439 | 0.251 | 0.950 | 0.948 |

- **Flow patterns k is the strongest lever.** From k = 1 to k = 8, resilience rises from 0.749 to 0.950 and connectivity from 0.664 to 0.948, with length between 324 and 351 km.
- **Hazard aversion α has almost no effect on resilience in Delhi** (0.895–0.900 across α = 0 to 10). It lowers exposure from 0.268 to 0.248–0.249 at α = 6–10 and fault tolerance from 0.567 to 0.490.
- The other parameters (I₀, μ) were studied in the earlier Nanjing version and were not repeated here, to keep within the compute budget.

## 4. Ablation (static and dynamic, seeds 0–2)

| City | Variant | Length km | Fault tolerance | Exposure | Resilience | Pairs connected | Dynamic mean service |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Delhi | Full HARP | 351.0 | 0.518 | 0.257 | 0.896 | 0.875 | 0.945 |
| Delhi | without hazard term (α = 0) | 352.2 | 0.567 | 0.268 | 0.898 | 0.884 | 0.946 |
| Delhi | without demand-to-hospital flow | 386.4 | 0.684 | 0.253 | 0.963 | 0.961 | 0.984 |
| Delhi | without multi-pattern averaging (k = 1) | 323.6 | 0.509 | 0.241 | 0.749 | 0.664 | 0.819 |
| Delhi | without re-growth kick | – | – | – | – | – | 0.936 at 278 km |
| Delhi | cold restart | – | – | – | – | – | 0.994 at 876 km |
| Mumbai | Full HARP | 284.1 | 0.398 | 0.216 | 0.967 | 0.976 | 0.814 |
| Mumbai | without hazard term (α = 0) | 276.3 | 0.513 | 0.286 | 0.957 | 0.986 | 0.821 |
| Mumbai | without demand-to-hospital flow | 315.7 | 0.624 | 0.215 | 0.986 | 0.993 | 0.823 |
| Mumbai | without multi-pattern averaging (k = 1) | 272.9 | 0.328 | 0.207 | 0.866 | 0.857 | 0.758 |
| Mumbai | without re-growth kick | – | – | – | – | – | 0.812 at 201 km |
| Mumbai | cold restart | – | – | – | – | – | 0.901 at 628 km |
| Bengaluru | Full HARP | 345.3 | 0.269 | 0.110 | 0.985 | 0.984 | 0.994 |
| Bengaluru | without hazard term (α = 0) | 337.2 | 0.288 | 0.120 | 0.985 | 0.984 | 0.994 |
| Bengaluru | without demand-to-hospital flow | 376.3 | 0.646 | 0.105 | 0.983 | 0.969 | 0.992 |
| Bengaluru | without multi-pattern averaging (k = 1) | 328.8 | 0.211 | 0.114 | 0.897 | 0.884 | 0.924 |
| Bengaluru | without re-growth kick | – | – | – | – | – | 0.993 at 305 km |
| Bengaluru | cold restart | – | – | – | – | – | 0.998 at 875 km |
| Hyderabad | Full HARP | 210.6 | 0.434 | 0.298 | 0.997 | 1.000 | 0.985 |
| Hyderabad | without hazard term (α = 0) | 198.1 | 0.385 | 0.352 | 0.995 | 1.000 | 0.985 |
| Hyderabad | without demand-to-hospital flow | 241.2 | 0.763 | 0.311 | 0.994 | 1.000 | 0.985 |
| Hyderabad | without multi-pattern averaging (k = 1) | 203.9 | 0.267 | 0.305 | 0.967 | 0.972 | 0.967 |
| Hyderabad | without re-growth kick | – | – | – | – | – | 0.984 at 166 km |
| Hyderabad | cold restart | – | – | – | – | – | 0.991 at 627 km |
| Chennai | Full HARP | 184.4 | 0.390 | 0.197 | 0.996 | 0.995 | 0.980 |
| Chennai | without hazard term (α = 0) | 195.4 | 0.624 | 0.244 | 0.991 | 0.990 | 0.979 |
| Chennai | without demand-to-hospital flow | 197.6 | 0.643 | 0.219 | 0.998 | 1.000 | 0.984 |
| Chennai | without multi-pattern averaging (k = 1) | 179.6 | 0.416 | 0.204 | 0.886 | 0.873 | 0.922 |
| Chennai | without re-growth kick | – | – | – | – | – | 0.979 at 151 km |
| Chennai | cold restart | – | – | – | – | – | 0.991 at 448 km |

Findings, including the negative ones:

- **Multi-pattern averaging is the component that matters.** Removing it (k = 1) costs resilience in every city: 0.147 in Delhi, 0.101 in Mumbai, 0.088 in Bengaluru, 0.030 in Hyderabad and 0.110 in Chennai. Dynamic service falls in every city too.
- **The hazard term lowers flood exposure in every city:** Delhi 0.268 → 0.257, Mumbai 0.286 → 0.216, Bengaluru 0.120 → 0.110, Hyderabad 0.352 → 0.298, Chennai 0.244 → 0.197. Its effect on resilience is small: +0.010 in Mumbai, +0.005 in Chennai, +0.002 in Hyderabad, and −0.002 to 0.000 elsewhere.
- **Demand-to-hospital flow did not help resilience.** Replacing it with Tero-style random pairs, while keeping k = 4, α = 3 and the kick, gives higher resilience in Delhi (0.963 against 0.896), Mumbai (0.986 against 0.967) and Chennai (0.998 against 0.996), and slightly lower in Bengaluru and Hyderabad. It also gives much higher fault tolerance in every city, at 13–35 km more length. Demand flow buys a shorter network that is targeted at access; it does not buy robustness. This should be weighed when choosing a configuration.

## 5. Testing report

`python -m physaroute.pipeline test` runs 29 tests, all passing. Two tests run once per city.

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
| Data (× 5 cities) | `test_real_network_integrity` | Each city's graph is connected for all terminals, lengths are positive, hazards are in [0, 1], terminals lie inside the city's box |
| Data | `test_metro_station_lines_from_osm_routes` | Stations get the lines whose OSM route relations pass within 300 m |
| Cities | `test_unknown_city_rejected` | An unknown city id raises an error |
| Cities | `test_run_cache_is_per_city` | Runs of the same configuration in two cities are stored separately |
| Baseline A | `test_original_repository_runs_unmodified` | The cloned original code imports and steps without error |
| Reporting (× 5 cities) | `test_summary_matches_stored_runs` | Each city's published summary means equal the means of its stored run files |

**Additional checks** carried out for this version:

- **Browser.** Every page (Overview, Live simulation, City environment, Algorithm lab, Results, Methodology, Experiments) was loaded for each of the five cities through the sidebar city switcher, in Chrome at 1440 × 900, with an automated check for console errors, failed requests and error notices. None were found.
- **Integrity.** `git status` in `original_slimemould/` is clean (commit `7d2ad20`); the baseline code was not modified.
- **Reproducibility.** Re-running `experiments all` reuses every stored run, matched by configuration hash, and regenerates identical summary tables.
- **Known limitation of the cache.** The hash covers the city, method, seed and parameter overrides, not the code defaults. After changing a default in `PhysarumParams`, delete the affected files in `results/<city>/runs/`.
