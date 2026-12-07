# Generated results tables: Mumbai

Built from 83 stored runs. Values are mean ± 95% t-interval over seeds.

## Main comparison

| Method | n | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity | runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 3 | 302.2 ± 6.2 | 1.125 ± 0.013 | 1.515 ± 0.079 | 0.285 ± 0.046 | 0.304 ± 0.021 | 0.954 ± 0.002 | 1.000 ± 0.000 | 214.5 ± 4.3 |
| Tero 2010 Physarum solver | 10 | 288.0 ± 4.6 | 1.220 ± 0.057 | 1.095 ± 0.011 | 0.759 ± 0.030 | 0.299 ± 0.009 | 0.904 ± 0.015 | 0.815 ± 0.026 | 8.5 ± 1.4 |
| HARP (proposed) | 10 | 281.8 ± 3.7 | 1.182 ± 0.017 | 1.166 ± 0.008 | 0.379 ± 0.023 | 0.209 ± 0.007 | 0.974 ± 0.008 | 0.983 ± 0.009 | 7.8 ± 0.2 |
| Steiner tree (Mehlhorn) | 1 | 248.5 ± 0.0 | 1.111 ± 0.000 | 2.253 ± 0.000 | 0.000 ± 0.000 | 0.282 ± 0.000 | 0.953 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Hazard-weighted Steiner | 1 | 258.2 ± 0.0 | 1.124 ± 0.000 | 1.529 ± 0.000 | 0.000 ± 0.000 | 0.215 ± 0.000 | 0.985 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Steiner + bridge augmentation | 1 | 423.6 ± 0.0 | 1.066 ± 0.000 | 1.436 ± 0.000 | 0.996 ± 0.000 | 0.326 ± 0.000 | 0.976 ± 0.000 | 1.000 ± 0.000 | 2.7 ± 0.0 |
| All-pairs Dijkstra union | 1 | 902.9 ± 0.0 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.989 ± 0.000 | 0.299 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.5 ± 0.0 |
| Dijkstra nearest-hospital forest | 1 | 106.9 ± 0.0 | 1.000 ± 0.000 | 0.092 ± 0.000 | 0.000 ± 0.000 | 0.240 ± 0.000 | 0.904 ± 0.000 | 0.010 ± 0.000 | 0.2 ± 0.0 |
| Terminal MST (metric closure) | 1 | 248.5 ± 0.0 | 1.111 ± 0.000 | 2.253 ± 0.000 | 0.000 ± 0.000 | 0.282 ± 0.000 | 0.953 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |

## Dynamic rising flood

| Strategy | n | mean service | worst service | thick-tube service | mean km during flood | mean recovery iters | unrecovered stages |
|---|---|---|---|---|---|---|---|
| tero | 5 | 0.789 ± 0.006 | 0.611 ± 0.020 | 0.624 ± 0.010 | 205.3 ± 3.1 | 5.8 | 0/25 |
| harp_k8 | 5 | 0.822 ± 0.001 | 0.659 ± 0.000 | 0.537 ± 0.009 | 198.5 ± 0.6 | 0.0 | 0/25 |
| harp_full | 5 | 0.814 ± 0.002 | 0.654 ± 0.008 | 0.533 ± 0.010 | 199.6 ± 2.5 | 0.0 | 0/25 |
| no_hazard | 3 | 0.821 ± 0.003 | 0.654 ± 0.017 | 0.626 ± 0.014 | 199.9 ± 1.3 | 0.0 | 5/15 |
| no_demand | 3 | 0.823 ± 0.003 | 0.659 ± 0.000 | 0.622 ± 0.003 | 225.4 ± 1.6 | 0.5 | 0/15 |
| no_multisource | 3 | 0.758 ± 0.011 | 0.581 ± 0.070 | 0.451 ± 0.041 | 200.2 ± 1.8 | 0.0 | 0/15 |
| no_boost | 3 | 0.812 ± 0.005 | 0.632 ± 0.025 | 0.565 ± 0.006 | 201.2 ± 5.8 | 0.0 | 0/15 |
| cold_restart | 3 | 0.901 ± 0.000 | 0.659 ± 0.000 | 0.687 ± 0.010 | 628.1 ± 1.9 | 0.0 | 0/15 |
| steiner | 1 | 0.956 ± 0.000 | 0.879 ± 0.000 | 0.956 ± 0.000 | 197.6 ± 0.0 |  | static |
| steiner_hazard | 1 | 0.989 ± 0.000 | 0.966 ± 0.000 | 0.989 ± 0.000 | 216.9 ± 0.0 |  | static |
| steiner_aug | 1 | 0.972 ± 0.000 | 0.931 ± 0.000 | 0.972 ± 0.000 | 321.9 ± 0.0 |  | static |
| sp_union | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 698.0 ± 0.0 |  | static |
| steiner_resolve | 1 | 0.817 ± 0.000 | 0.659 ± 0.000 | 0.817 ± 0.000 | 178.1 ± 0.0 |  | static |

## Ablation (static)

| Variant | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|
| harp_full | 284.1 ± 20.2 | 1.175 ± 0.043 | 1.167 ± 0.033 | 0.398 ± 0.108 | 0.216 ± 0.019 | 0.967 ± 0.021 | 0.976 ± 0.015 |
| no_hazard | 276.3 ± 14.4 | 1.113 ± 0.086 | 1.180 ± 0.046 | 0.513 ± 0.072 | 0.286 ± 0.034 | 0.957 ± 0.033 | 0.986 ± 0.039 |
| no_demand | 315.7 ± 4.2 | 1.141 ± 0.033 | 1.115 ± 0.011 | 0.624 ± 0.060 | 0.215 ± 0.008 | 0.986 ± 0.002 | 0.993 ± 0.015 |
| no_multisource | 272.9 ± 17.1 | 1.127 ± 0.143 | 1.174 ± 0.034 | 0.328 ± 0.094 | 0.207 ± 0.004 | 0.866 ± 0.057 | 0.857 ± 0.050 |

## Sensitivity (HARP, 3 seeds)

| Parameter | Value | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|---|
| alpha_hazard | 0.0 | 276.3 ± 14.4 | 1.113 ± 0.086 | 1.180 ± 0.046 | 0.513 ± 0.072 | 0.286 ± 0.034 | 0.957 ± 0.033 | 0.986 ± 0.039 |
| alpha_hazard | 3.0 | 284.1 ± 20.2 | 1.175 ± 0.043 | 1.167 ± 0.033 | 0.398 ± 0.108 | 0.216 ± 0.019 | 0.967 ± 0.021 | 0.976 ± 0.015 |
| k_sources | 1 | 272.9 ± 17.1 | 1.127 ± 0.143 | 1.174 ± 0.034 | 0.328 ± 0.094 | 0.207 ± 0.004 | 0.866 ± 0.057 | 0.857 ± 0.050 |
| k_sources | 4 | 284.1 ± 20.2 | 1.175 ± 0.043 | 1.167 ± 0.033 | 0.398 ± 0.108 | 0.216 ± 0.019 | 0.967 ± 0.021 | 0.976 ± 0.015 |
| k_sources | 8 | 277.7 ± 2.9 | 1.169 ± 0.007 | 1.159 ± 0.004 | 0.345 ± 0.074 | 0.205 ± 0.004 | 0.990 ± 0.005 | 1.000 ± 0.000 |

## Paired Wilcoxon tests

| Comparison | Metric | n | Mean diff (2nd − 1st) | rank-biserial r | p |
|---|---|---|---|---|---|
| harp_vs_tero | TL_km | 10 | -6.1788 | -0.71 | 0.04883 |
| harp_vs_tero | MD_stretch | 10 | 0.0710 | 1.00 | 0.001953 |
| harp_vs_tero | AD_stretch | 10 | -0.0377 | -0.49 | 0.1934 |
| harp_vs_tero | FT_length | 10 | -0.3801 | -1.00 | 0.001953 |
| harp_vs_tero | hazard_exposure | 10 | -0.0907 | -1.00 | 0.001953 |
| harp_vs_tero | resilience_index | 10 | 0.0709 | 1.00 | 0.001953 |
| harp_vs_tero | terminal_connectivity | 10 | 0.1689 | 1.00 | 0.001953 |
| harp_vs_tero | demand_served | 10 | 0.0385 | 1.00 | 0.001953 |
| harp_vs_tero | runtime_s | 10 | -0.6515 | -0.24 | 0.5566 |
| harp_vs_tero | edges | 10 | 99.0000 | 1.00 | 0.001953 |
| harp_vs_original | TL_km | 3 |  |  | n/a |
| harp_vs_original | MD_stretch | 3 |  |  | n/a |
| harp_vs_original | AD_stretch | 3 |  |  | n/a |
| harp_vs_original | FT_length | 3 |  |  | n/a |
| harp_vs_original | hazard_exposure | 3 |  |  | n/a |
| harp_vs_original | resilience_index | 3 |  |  | n/a |
| harp_vs_original | terminal_connectivity | 3 |  |  | n/a |
| harp_vs_original | demand_served | 3 |  |  | n/a |
| harp_vs_original | runtime_s | 3 |  |  | n/a |
| harp_vs_original | edges | 3 |  |  | n/a |
| harp_k8_vs_tero | TL_km | 10 | -7.9428 | -1.00 | 0.001953 |
| harp_k8_vs_tero | MD_stretch | 10 | 0.0644 | 1.00 | 0.001953 |
| harp_k8_vs_tero | AD_stretch | 10 | -0.0551 | -0.64 | 0.08398 |
| harp_k8_vs_tero | FT_length | 10 | -0.3950 | -1.00 | 0.001953 |
| harp_k8_vs_tero | hazard_exposure | 10 | -0.0932 | -1.00 | 0.001953 |
| harp_k8_vs_tero | resilience_index | 10 | 0.0839 | 1.00 | 0.001953 |
| harp_k8_vs_tero | terminal_connectivity | 10 | 0.1844 | 1.00 | 0.001953 |
| harp_k8_vs_tero | demand_served | 10 | 0.0529 | 1.00 | 0.001953 |
| harp_k8_vs_tero | runtime_s | 10 | 0.3994 | 0.27 | 0.4922 |
| harp_k8_vs_tero | edges | 10 | 85.9000 | 1.00 | 0.001953 |
| harp_k8_vs_harp | TL_km | 10 | -1.7640 | -0.24 | 0.5566 |
| harp_k8_vs_harp | MD_stretch | 10 | -0.0066 | -0.38 | 0.3223 |
| harp_k8_vs_harp | AD_stretch | 10 | -0.0174 | -0.60 | 0.1055 |
| harp_k8_vs_harp | FT_length | 10 | -0.0149 | -0.35 | 0.375 |
| harp_k8_vs_harp | hazard_exposure | 10 | -0.0025 | -0.35 | 0.375 |
| harp_k8_vs_harp | resilience_index | 10 | 0.0130 | 0.87 | 0.01953 |
| harp_k8_vs_harp | terminal_connectivity | 10 | 0.0155 | 0.94 | 0.01562 |
| harp_k8_vs_harp | demand_served | 10 | 0.0144 | 0.94 | 0.01562 |
| harp_k8_vs_harp | runtime_s | 10 | 1.0508 | 1.00 | 0.001953 |
| harp_k8_vs_harp | edges | 10 | -13.1000 | -0.38 | 0.3105 |
| dynamic_auc_harp_full_vs_tero | service_auc | 5 | 0.0250 ± 0.0000 |  | 0.0625 |
| dynamic_auc_harp_k8_vs_tero | service_auc | 5 | 0.0329 ± 0.0000 |  | 0.0625 |
