# Generated results tables: Chennai

Built from 83 stored runs. Values are mean ± 95% t-interval over seeds.

## Main comparison

| Method | n | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity | runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 3 | 205.6 ± 8.8 | 1.093 ± 0.118 | 1.493 ± 0.160 | 0.309 ± 0.121 | 0.207 ± 0.002 | 0.988 ± 0.000 | 1.000 ± 0.000 | 46.2 ± 1.6 |
| Tero 2010 Physarum solver | 10 | 202.3 ± 3.3 | 1.046 ± 0.030 | 1.146 ± 0.017 | 0.769 ± 0.024 | 0.274 ± 0.009 | 0.929 ± 0.028 | 0.865 ± 0.029 | 3.7 ± 0.1 |
| HARP (proposed) | 10 | 185.0 ± 2.0 | 1.065 ± 0.024 | 1.223 ± 0.016 | 0.399 ± 0.029 | 0.199 ± 0.004 | 0.996 ± 0.003 | 0.996 ± 0.005 | 4.2 ± 0.2 |
| Steiner tree (Mehlhorn) | 1 | 167.4 ± 0.0 | 1.047 ± 0.000 | 1.619 ± 0.000 | 0.000 ± 0.000 | 0.229 ± 0.000 | 0.993 ± 0.000 | 1.000 ± 0.000 | 0.0 ± 0.0 |
| Hazard-weighted Steiner | 1 | 170.0 ± 0.0 | 1.044 ± 0.000 | 1.557 ± 0.000 | 0.000 ± 0.000 | 0.201 ± 0.000 | 0.996 ± 0.000 | 1.000 ± 0.000 | 0.0 ± 0.0 |
| Steiner + bridge augmentation | 1 | 303.1 ± 0.0 | 1.031 ± 0.000 | 1.306 ± 0.000 | 0.980 ± 0.000 | 0.269 ± 0.000 | 0.995 ± 0.000 | 1.000 ± 0.000 | 0.8 ± 0.0 |
| All-pairs Dijkstra union | 1 | 598.8 ± 0.0 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.984 ± 0.000 | 0.273 ± 0.000 | 0.999 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Dijkstra nearest-hospital forest | 1 | 80.6 ± 0.0 | 1.000 ± 0.000 | 0.227 ± 0.000 | 0.000 ± 0.000 | 0.121 ± 0.000 | 0.984 ± 0.000 | 0.020 ± 0.000 | 0.0 ± 0.0 |
| Terminal MST (metric closure) | 1 | 167.4 ± 0.0 | 1.047 ± 0.000 | 1.619 ± 0.000 | 0.000 ± 0.000 | 0.229 ± 0.000 | 0.993 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |

## Dynamic rising flood

| Strategy | n | mean service | worst service | thick-tube service | mean km during flood | mean recovery iters | unrecovered stages |
|---|---|---|---|---|---|---|---|
| tero | 5 | 0.948 ± 0.005 | 0.863 ± 0.030 | 0.795 ± 0.015 | 157.2 ± 0.5 | 2.2 | 0/25 |
| harp_k8 | 5 | 0.984 ± 0.001 | 0.925 ± 0.007 | 0.774 ± 0.014 | 153.4 ± 1.6 | 1.3 | 0/25 |
| harp_full | 5 | 0.980 ± 0.002 | 0.913 ± 0.007 | 0.769 ± 0.011 | 152.0 ± 1.1 | 0.0 | 0/25 |
| no_hazard | 3 | 0.979 ± 0.003 | 0.916 ± 0.000 | 0.768 ± 0.011 | 152.8 ± 3.8 | 0.0 | 0/15 |
| no_demand | 3 | 0.984 ± 0.002 | 0.924 ± 0.017 | 0.872 ± 0.018 | 163.1 ± 2.3 | 0.0 | 0/15 |
| no_multisource | 3 | 0.922 ± 0.031 | 0.835 ± 0.075 | 0.708 ± 0.104 | 149.5 ± 3.1 | 5.7 | 1/15 |
| no_boost | 3 | 0.979 ± 0.004 | 0.916 ± 0.000 | 0.772 ± 0.028 | 151.4 ± 3.0 | 0.0 | 0/15 |
| cold_restart | 3 | 0.991 ± 0.000 | 0.928 ± 0.000 | 0.858 ± 0.007 | 448.3 ± 1.7 | 0.0 | 0/15 |
| steiner | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 137.9 ± 0.0 |  | static |
| steiner_hazard | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 143.7 ± 0.0 |  | static |
| steiner_aug | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 239.3 ± 0.0 |  | static |
| sp_union | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 473.2 ± 0.0 |  | static |
| steiner_resolve | 1 | 0.983 ± 0.000 | 0.928 ± 0.000 | 0.983 ± 0.000 | 137.6 ± 0.0 |  | static |

## Ablation (static)

| Variant | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|
| harp_full | 184.4 ± 2.9 | 1.099 ± 0.035 | 1.214 ± 0.037 | 0.390 ± 0.089 | 0.197 ± 0.006 | 0.996 ± 0.011 | 0.995 ± 0.021 |
| no_hazard | 195.4 ± 12.3 | 1.027 ± 0.023 | 1.162 ± 0.067 | 0.624 ± 0.162 | 0.244 ± 0.017 | 0.991 ± 0.007 | 0.990 ± 0.021 |
| no_demand | 197.6 ± 3.6 | 1.049 ± 0.091 | 1.178 ± 0.048 | 0.643 ± 0.060 | 0.219 ± 0.016 | 0.998 ± 0.002 | 1.000 ± 0.000 |
| no_multisource | 179.6 ± 17.1 | 1.060 ± 0.043 | 1.231 ± 0.035 | 0.416 ± 0.259 | 0.204 ± 0.014 | 0.886 ± 0.053 | 0.873 ± 0.034 |

## Sensitivity (HARP, 3 seeds)

| Parameter | Value | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|---|
| alpha_hazard | 0.0 | 195.4 ± 12.3 | 1.027 ± 0.023 | 1.162 ± 0.067 | 0.624 ± 0.162 | 0.244 ± 0.017 | 0.991 ± 0.007 | 0.990 ± 0.021 |
| alpha_hazard | 3.0 | 184.4 ± 2.9 | 1.099 ± 0.035 | 1.214 ± 0.037 | 0.390 ± 0.089 | 0.197 ± 0.006 | 0.996 ± 0.011 | 0.995 ± 0.021 |
| k_sources | 1 | 179.6 ± 17.1 | 1.060 ± 0.043 | 1.231 ± 0.035 | 0.416 ± 0.259 | 0.204 ± 0.014 | 0.886 ± 0.053 | 0.873 ± 0.034 |
| k_sources | 4 | 184.4 ± 2.9 | 1.099 ± 0.035 | 1.214 ± 0.037 | 0.390 ± 0.089 | 0.197 ± 0.006 | 0.996 ± 0.011 | 0.995 ± 0.021 |
| k_sources | 8 | 185.8 ± 12.3 | 1.027 ± 0.001 | 1.222 ± 0.029 | 0.436 ± 0.221 | 0.203 ± 0.020 | 0.998 ± 0.001 | 1.000 ± 0.000 |

## Paired Wilcoxon tests

| Comparison | Metric | n | Mean diff (2nd − 1st) | rank-biserial r | p |
|---|---|---|---|---|---|
| harp_vs_tero | TL_km | 10 | -17.2732 | -1.00 | 0.001953 |
| harp_vs_tero | MD_stretch | 10 | 0.0774 | 1.00 | 0.001953 |
| harp_vs_tero | AD_stretch | 10 | 0.0186 | 0.16 | 0.6953 |
| harp_vs_tero | FT_length | 10 | -0.3698 | -1.00 | 0.001953 |
| harp_vs_tero | hazard_exposure | 10 | -0.0744 | -1.00 | 0.001953 |
| harp_vs_tero | resilience_index | 10 | 0.0663 | 1.00 | 0.001953 |
| harp_vs_tero | terminal_connectivity | 10 | 0.1309 | 1.00 | 0.001953 |
| harp_vs_tero | demand_served | 10 | 0.0613 | 1.00 | 0.001953 |
| harp_vs_tero | runtime_s | 10 | 0.5159 | 1.00 | 0.001953 |
| harp_vs_tero | edges | 10 | -27.7000 | -1.00 | 0.001953 |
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
| harp_k8_vs_tero | TL_km | 10 | -16.1864 | -1.00 | 0.001953 |
| harp_k8_vs_tero | MD_stretch | 10 | 0.0793 | 1.00 | 0.001953 |
| harp_k8_vs_tero | AD_stretch | 10 | -0.0057 | -0.27 | 0.4922 |
| harp_k8_vs_tero | FT_length | 10 | -0.3445 | -1.00 | 0.001953 |
| harp_k8_vs_tero | hazard_exposure | 10 | -0.0727 | -1.00 | 0.001953 |
| harp_k8_vs_tero | resilience_index | 10 | 0.0690 | 1.00 | 0.001953 |
| harp_k8_vs_tero | terminal_connectivity | 10 | 0.1353 | 1.00 | 0.001953 |
| harp_k8_vs_tero | demand_served | 10 | 0.0645 | 1.00 | 0.001953 |
| harp_k8_vs_tero | runtime_s | 10 | 0.7397 | 1.00 | 0.001953 |
| harp_k8_vs_tero | edges | 10 | -26.8000 | -0.96 | 0.003906 |
| harp_k8_vs_harp | TL_km | 10 | 1.0868 | 0.27 | 0.4922 |
| harp_k8_vs_harp | MD_stretch | 10 | 0.0019 | -0.02 | 1 |
| harp_k8_vs_harp | AD_stretch | 10 | -0.0243 | -0.60 | 0.1055 |
| harp_k8_vs_harp | FT_length | 10 | 0.0253 | 0.42 | 0.2754 |
| harp_k8_vs_harp | hazard_exposure | 10 | 0.0017 | 0.31 | 0.4316 |
| harp_k8_vs_harp | resilience_index | 10 | 0.0027 | 0.50 | 0.2656 |
| harp_k8_vs_harp | terminal_connectivity | 10 | 0.0044 | 1.00 | 0.25 |
| harp_k8_vs_harp | demand_served | 10 | 0.0032 | 1.00 | 0.25 |
| harp_k8_vs_harp | runtime_s | 10 | 0.2238 | 0.56 | 0.1309 |
| harp_k8_vs_harp | edges | 10 | 0.9000 | 0.09 | 0.8457 |
| dynamic_auc_harp_full_vs_tero | service_auc | 5 | 0.0320 ± 0.0000 |  | 0.0625 |
| dynamic_auc_harp_k8_vs_tero | service_auc | 5 | 0.0358 ± 0.0000 |  | 0.0625 |
