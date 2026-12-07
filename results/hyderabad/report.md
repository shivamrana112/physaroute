# Generated results tables: Hyderabad

Built from 83 stored runs. Values are mean ± 95% t-interval over seeds.

## Main comparison

| Method | n | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity | runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 3 | 223.9 ± 14.8 | 1.050 ± 0.011 | 1.456 ± 0.008 | 0.543 ± 0.044 | 0.361 ± 0.042 | 0.986 ± 0.003 | 0.986 ± 0.060 | 202.5 ± 275.9 |
| Tero 2010 Physarum solver | 10 | 226.1 ± 7.5 | 1.117 ± 0.030 | 1.148 ± 0.015 | 0.740 ± 0.065 | 0.338 ± 0.012 | 0.976 ± 0.011 | 0.908 ± 0.017 | 5.3 ± 0.1 |
| HARP (proposed) | 10 | 207.2 ± 3.1 | 1.051 ± 0.012 | 1.221 ± 0.007 | 0.376 ± 0.051 | 0.302 ± 0.004 | 0.998 ± 0.001 | 1.000 ± 0.000 | 6.2 ± 0.4 |
| Steiner tree (Mehlhorn) | 1 | 186.0 ± 0.0 | 1.023 ± 0.000 | 1.374 ± 0.000 | 0.000 ± 0.000 | 0.347 ± 0.000 | 0.998 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Hazard-weighted Steiner | 1 | 194.1 ± 0.0 | 1.030 ± 0.000 | 1.450 ± 0.000 | 0.000 ± 0.000 | 0.298 ± 0.000 | 0.996 ± 0.000 | 1.000 ± 0.000 | 0.0 ± 0.0 |
| Steiner + bridge augmentation | 1 | 356.5 ± 0.0 | 1.020 ± 0.000 | 1.202 ± 0.000 | 0.992 ± 0.000 | 0.298 ± 0.000 | 0.999 ± 0.000 | 1.000 ± 0.000 | 1.6 ± 0.0 |
| All-pairs Dijkstra union | 1 | 737.6 ± 0.0 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.991 ± 0.000 | 0.310 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.3 ± 0.0 |
| Dijkstra nearest-hospital forest | 1 | 62.6 ± 0.0 | 1.000 ± 0.000 | 0.116 ± 0.000 | 0.000 ± 0.000 | 0.414 ± 0.000 | 0.967 ± 0.000 | 0.010 ± 0.000 | 0.1 ± 0.0 |
| Terminal MST (metric closure) | 1 | 186.0 ± 0.0 | 1.023 ± 0.000 | 1.374 ± 0.000 | 0.000 ± 0.000 | 0.347 ± 0.000 | 0.998 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |

## Dynamic rising flood

| Strategy | n | mean service | worst service | thick-tube service | mean km during flood | mean recovery iters | unrecovered stages |
|---|---|---|---|---|---|---|---|
| tero | 5 | 0.968 ± 0.004 | 0.893 ± 0.039 | 0.872 ± 0.009 | 187.3 ± 3.5 | 4.3 | 1/25 |
| harp_k8 | 5 | 0.985 ± 0.000 | 0.939 ± 0.000 | 0.939 ± 0.005 | 168.0 ± 0.8 | 4.9 | 2/25 |
| harp_full | 5 | 0.985 ± 0.001 | 0.939 ± 0.000 | 0.915 ± 0.010 | 166.8 ± 2.8 | 5.8 | 3/25 |
| no_hazard | 3 | 0.985 ± 0.001 | 0.939 ± 0.000 | 0.913 ± 0.016 | 165.5 ± 6.0 | 5.9 | 0/15 |
| no_demand | 3 | 0.985 ± 0.000 | 0.939 ± 0.000 | 0.905 ± 0.006 | 191.5 ± 4.4 | 8.0 | 2/15 |
| no_multisource | 3 | 0.967 ± 0.020 | 0.917 ± 0.033 | 0.863 ± 0.021 | 169.9 ± 11.8 | 27.7 | 0/15 |
| no_boost | 3 | 0.984 ± 0.000 | 0.924 ± 0.033 | 0.919 ± 0.009 | 166.3 ± 6.9 | 2.3 | 1/15 |
| cold_restart | 3 | 0.991 ± 0.000 | 0.939 ± 0.000 | 0.917 ± 0.018 | 627.5 ± 1.6 | 0.0 | 0/15 |
| steiner | 1 | 0.990 ± 0.000 | 0.970 ± 0.000 | 0.990 ± 0.000 | 138.2 ± 0.0 |  | static |
| steiner_hazard | 1 | 0.994 ± 0.000 | 0.970 ± 0.000 | 0.994 ± 0.000 | 150.5 ± 0.0 |  | static |
| steiner_aug | 1 | 0.994 ± 0.000 | 0.970 ± 0.000 | 0.994 ± 0.000 | 275.4 ± 0.0 |  | static |
| sp_union | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 564.1 ± 0.0 |  | static |
| steiner_resolve | 1 | 0.984 ± 0.000 | 0.939 ± 0.000 | 0.984 ± 0.000 | 151.0 ± 0.0 |  | static |

## Ablation (static)

| Variant | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|
| harp_full | 210.6 ± 3.2 | 1.054 ± 0.048 | 1.223 ± 0.013 | 0.434 ± 0.091 | 0.298 ± 0.011 | 0.997 ± 0.004 | 1.000 ± 0.000 |
| no_hazard | 198.1 ± 4.5 | 1.059 ± 0.046 | 1.208 ± 0.005 | 0.385 ± 0.047 | 0.352 ± 0.009 | 0.995 ± 0.011 | 1.000 ± 0.000 |
| no_demand | 241.2 ± 12.1 | 1.066 ± 0.070 | 1.152 ± 0.014 | 0.763 ± 0.042 | 0.311 ± 0.023 | 0.994 ± 0.005 | 1.000 ± 0.000 |
| no_multisource | 203.9 ± 19.9 | 1.054 ± 0.034 | 1.243 ± 0.011 | 0.267 ± 0.151 | 0.305 ± 0.037 | 0.967 ± 0.034 | 0.972 ± 0.034 |

## Sensitivity (HARP, 3 seeds)

| Parameter | Value | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|---|
| alpha_hazard | 0.0 | 198.1 ± 4.5 | 1.059 ± 0.046 | 1.208 ± 0.005 | 0.385 ± 0.047 | 0.352 ± 0.009 | 0.995 ± 0.011 | 1.000 ± 0.000 |
| alpha_hazard | 3.0 | 210.6 ± 3.2 | 1.054 ± 0.048 | 1.223 ± 0.013 | 0.434 ± 0.091 | 0.298 ± 0.011 | 0.997 ± 0.004 | 1.000 ± 0.000 |
| k_sources | 1 | 203.9 ± 19.9 | 1.054 ± 0.034 | 1.243 ± 0.011 | 0.267 ± 0.151 | 0.305 ± 0.037 | 0.967 ± 0.034 | 0.972 ± 0.034 |
| k_sources | 4 | 210.6 ± 3.2 | 1.054 ± 0.048 | 1.223 ± 0.013 | 0.434 ± 0.091 | 0.298 ± 0.011 | 0.997 ± 0.004 | 1.000 ± 0.000 |
| k_sources | 8 | 207.4 ± 11.7 | 1.034 ± 0.018 | 1.216 ± 0.027 | 0.336 ± 0.018 | 0.296 ± 0.003 | 0.999 ± 0.000 | 1.000 ± 0.000 |

## Paired Wilcoxon tests

| Comparison | Metric | n | Mean diff (2nd − 1st) | rank-biserial r | p |
|---|---|---|---|---|---|
| harp_vs_tero | TL_km | 10 | -18.9233 | -0.96 | 0.003906 |
| harp_vs_tero | MD_stretch | 10 | 0.0728 | 1.00 | 0.001953 |
| harp_vs_tero | AD_stretch | 10 | -0.0664 | -1.00 | 0.001953 |
| harp_vs_tero | FT_length | 10 | -0.3633 | -1.00 | 0.001953 |
| harp_vs_tero | hazard_exposure | 10 | -0.0358 | -1.00 | 0.001953 |
| harp_vs_tero | resilience_index | 10 | 0.0212 | 1.00 | 0.001953 |
| harp_vs_tero | terminal_connectivity | 10 | 0.0917 | 1.00 | 0.001953 |
| harp_vs_tero | demand_served | 10 | 0.0197 | 1.00 | 0.01562 |
| harp_vs_tero | runtime_s | 10 | 0.8343 | 1.00 | 0.001953 |
| harp_vs_tero | edges | 10 | -28.9000 | -0.75 | 0.03711 |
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
| harp_k8_vs_tero | TL_km | 10 | -22.0024 | -1.00 | 0.001953 |
| harp_k8_vs_tero | MD_stretch | 10 | 0.0765 | 1.00 | 0.001953 |
| harp_k8_vs_tero | AD_stretch | 10 | -0.0752 | -1.00 | 0.001953 |
| harp_k8_vs_tero | FT_length | 10 | -0.4079 | -1.00 | 0.001953 |
| harp_k8_vs_tero | hazard_exposure | 10 | -0.0390 | -1.00 | 0.001953 |
| harp_k8_vs_tero | resilience_index | 10 | 0.0215 | 1.00 | 0.001953 |
| harp_k8_vs_tero | terminal_connectivity | 10 | 0.0917 | 1.00 | 0.001953 |
| harp_k8_vs_tero | demand_served | 10 | 0.0197 | 1.00 | 0.01562 |
| harp_k8_vs_tero | runtime_s | 10 | 0.9517 | 1.00 | 0.001953 |
| harp_k8_vs_tero | edges | 10 | -34.4000 | -0.89 | 0.009766 |
| harp_k8_vs_harp | TL_km | 10 | -3.0791 | -0.64 | 0.08398 |
| harp_k8_vs_harp | MD_stretch | 10 | 0.0037 | 0.35 | 0.375 |
| harp_k8_vs_harp | AD_stretch | 10 | -0.0088 | -0.85 | 0.01367 |
| harp_k8_vs_harp | FT_length | 10 | -0.0446 | -0.71 | 0.04883 |
| harp_k8_vs_harp | hazard_exposure | 10 | -0.0032 | -0.42 | 0.2754 |
| harp_k8_vs_harp | resilience_index | 10 | 0.0003 | 0.07 | 1 |
| harp_k8_vs_harp | terminal_connectivity | 10 |  |  | n/a |
| harp_k8_vs_harp | demand_served | 10 |  |  | n/a |
| harp_k8_vs_harp | runtime_s | 10 | 0.1174 | 0.38 | 0.3223 |
| harp_k8_vs_harp | edges | 10 | -5.5000 | -0.42 | 0.2891 |
| dynamic_auc_harp_full_vs_tero | service_auc | 5 | 0.0163 ± 0.0000 |  | 0.0625 |
| dynamic_auc_harp_k8_vs_tero | service_auc | 5 | 0.0171 ± 0.0000 |  | 0.0625 |
