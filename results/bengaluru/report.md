# Generated results tables: Bengaluru

Built from 83 stored runs. Values are mean ± 95% t-interval over seeds.

## Main comparison

| Method | n | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity | runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 3 | 382.1 ± 8.1 | 1.056 ± 0.031 | 1.529 ± 0.101 | 0.318 ± 0.049 | 0.115 ± 0.008 | 0.991 ± 0.001 | 1.000 ± 0.000 | 189.8 ± 2.3 |
| Tero 2010 Physarum solver | 10 | 348.6 ± 8.7 | 1.062 ± 0.093 | 1.170 ± 0.016 | 0.630 ± 0.041 | 0.113 ± 0.011 | 0.894 ± 0.024 | 0.766 ± 0.024 | 6.2 ± 0.3 |
| HARP (proposed) | 10 | 343.2 ± 5.4 | 1.051 ± 0.017 | 1.277 ± 0.024 | 0.247 ± 0.072 | 0.111 ± 0.003 | 0.986 ± 0.007 | 0.985 ± 0.008 | 6.4 ± 0.2 |
| Steiner tree (Mehlhorn) | 1 | 319.5 ± 0.0 | 1.041 ± 0.000 | 1.538 ± 0.000 | 0.000 ± 0.000 | 0.114 ± 0.000 | 0.994 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Hazard-weighted Steiner | 1 | 318.4 ± 0.0 | 1.038 ± 0.000 | 1.485 ± 0.000 | 0.000 ± 0.000 | 0.113 ± 0.000 | 0.996 ± 0.000 | 1.000 ± 0.000 | 0.0 ± 0.0 |
| Steiner + bridge augmentation | 1 | 609.3 ± 0.0 | 1.023 ± 0.000 | 1.293 ± 0.000 | 0.954 ± 0.000 | 0.120 ± 0.000 | 0.998 ± 0.000 | 1.000 ± 0.000 | 1.6 ± 0.0 |
| All-pairs Dijkstra union | 1 | 1096.7 ± 0.0 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.965 ± 0.000 | 0.160 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.4 ± 0.0 |
| Dijkstra nearest-hospital forest | 1 | 93.7 ± 0.0 | 1.000 ± 0.000 | 0.133 ± 0.000 | 0.000 ± 0.000 | 0.237 ± 0.000 | 0.980 ± 0.000 | 0.006 ± 0.000 | 0.1 ± 0.0 |
| Terminal MST (metric closure) | 1 | 319.5 ± 0.0 | 1.041 ± 0.000 | 1.538 ± 0.000 | 0.000 ± 0.000 | 0.114 ± 0.000 | 0.994 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |

## Dynamic rising flood

| Strategy | n | mean service | worst service | thick-tube service | mean km during flood | mean recovery iters | unrecovered stages |
|---|---|---|---|---|---|---|---|
| tero | 5 | 0.901 ± 0.015 | 0.821 ± 0.023 | 0.674 ± 0.027 | 314.9 ± 6.8 | 1.3 | 0/25 |
| harp_k8 | 5 | 0.997 ± 0.000 | 0.983 ± 0.008 | 0.775 ± 0.008 | 303.6 ± 2.8 | 4.5 | 0/25 |
| harp_full | 5 | 0.994 ± 0.000 | 0.970 ± 0.009 | 0.756 ± 0.013 | 305.4 ± 4.2 | 6.1 | 0/25 |
| no_hazard | 3 | 0.994 ± 0.001 | 0.968 ± 0.024 | 0.766 ± 0.033 | 302.4 ± 5.0 | 8.5 | 0/15 |
| no_demand | 3 | 0.992 ± 0.004 | 0.954 ± 0.026 | 0.726 ± 0.021 | 339.9 ± 8.8 | 0.5 | 0/15 |
| no_multisource | 3 | 0.924 ± 0.035 | 0.839 ± 0.004 | 0.688 ± 0.022 | 304.2 ± 14.6 | 2.1 | 0/15 |
| no_boost | 3 | 0.993 ± 0.001 | 0.955 ± 0.023 | 0.766 ± 0.027 | 305.0 ± 3.3 | 1.1 | 0/15 |
| cold_restart | 3 | 0.998 ± 0.000 | 0.986 ± 0.000 | 0.790 ± 0.012 | 875.1 ± 4.5 | 0.0 | 0/15 |
| steiner | 1 | 0.990 ± 0.000 | 0.964 ± 0.000 | 0.990 ± 0.000 | 286.8 ± 0.0 |  | static |
| steiner_hazard | 1 | 0.993 ± 0.000 | 0.964 ± 0.000 | 0.993 ± 0.000 | 286.9 ± 0.0 |  | static |
| steiner_aug | 1 | 0.990 ± 0.000 | 0.964 ± 0.000 | 0.990 ± 0.000 | 544.5 ± 0.0 |  | static |
| sp_union | 1 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 947.0 ± 0.0 |  | static |
| steiner_resolve | 1 | 0.997 ± 0.000 | 0.986 ± 0.000 | 0.997 ± 0.000 | 287.7 ± 0.0 |  | static |

## Ablation (static)

| Variant | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|
| harp_full | 345.3 ± 10.7 | 1.032 ± 0.022 | 1.256 ± 0.049 | 0.269 ± 0.232 | 0.110 ± 0.003 | 0.985 ± 0.028 | 0.984 ± 0.027 |
| no_hazard | 337.2 ± 6.1 | 1.032 ± 0.030 | 1.264 ± 0.122 | 0.288 ± 0.163 | 0.120 ± 0.004 | 0.985 ± 0.026 | 0.984 ± 0.027 |
| no_demand | 376.3 ± 18.6 | 1.069 ± 0.105 | 1.172 ± 0.023 | 0.646 ± 0.018 | 0.105 ± 0.006 | 0.983 ± 0.009 | 0.969 ± 0.027 |
| no_multisource | 328.8 ± 28.2 | 0.936 ± 0.275 | 1.302 ± 0.162 | 0.211 ± 0.195 | 0.114 ± 0.009 | 0.897 ± 0.103 | 0.884 ± 0.122 |

## Sensitivity (HARP, 3 seeds)

| Parameter | Value | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|---|
| alpha_hazard | 0.0 | 337.2 ± 6.1 | 1.032 ± 0.030 | 1.264 ± 0.122 | 0.288 ± 0.163 | 0.120 ± 0.004 | 0.985 ± 0.026 | 0.984 ± 0.027 |
| alpha_hazard | 3.0 | 345.3 ± 10.7 | 1.032 ± 0.022 | 1.256 ± 0.049 | 0.269 ± 0.232 | 0.110 ± 0.003 | 0.985 ± 0.028 | 0.984 ± 0.027 |
| k_sources | 1 | 328.8 ± 28.2 | 0.936 ± 0.275 | 1.302 ± 0.162 | 0.211 ± 0.195 | 0.114 ± 0.009 | 0.897 ± 0.103 | 0.884 ± 0.122 |
| k_sources | 4 | 345.3 ± 10.7 | 1.032 ± 0.022 | 1.256 ± 0.049 | 0.269 ± 0.232 | 0.110 ± 0.003 | 0.985 ± 0.028 | 0.984 ± 0.027 |
| k_sources | 8 | 340.6 ± 6.8 | 1.056 ± 0.043 | 1.298 ± 0.061 | 0.150 ± 0.031 | 0.113 ± 0.004 | 0.997 ± 0.005 | 0.994 ± 0.014 |

## Paired Wilcoxon tests

| Comparison | Metric | n | Mean diff (2nd − 1st) | rank-biserial r | p |
|---|---|---|---|---|---|
| harp_vs_tero | TL_km | 10 | -5.4165 | -0.42 | 0.2754 |
| harp_vs_tero | MD_stretch | 10 | 0.1075 | 1.00 | 0.001953 |
| harp_vs_tero | AD_stretch | 10 | -0.0110 | -0.02 | 1 |
| harp_vs_tero | FT_length | 10 | -0.3833 | -1.00 | 0.001953 |
| harp_vs_tero | hazard_exposure | 10 | -0.0019 | -0.20 | 0.625 |
| harp_vs_tero | resilience_index | 10 | 0.0923 | 1.00 | 0.001953 |
| harp_vs_tero | terminal_connectivity | 10 | 0.2187 | 1.00 | 0.001953 |
| harp_vs_tero | demand_served | 10 | 0.0964 | 1.00 | 0.001953 |
| harp_vs_tero | runtime_s | 10 | 0.1763 | 0.38 | 0.3223 |
| harp_vs_tero | edges | 10 | 10.0000 | 0.42 | 0.2754 |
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
| harp_k8_vs_tero | TL_km | 10 | -8.3093 | -0.56 | 0.1309 |
| harp_k8_vs_tero | MD_stretch | 10 | 0.1432 | 1.00 | 0.001953 |
| harp_k8_vs_tero | AD_stretch | 10 | -0.0080 | 0.02 | 1 |
| harp_k8_vs_tero | FT_length | 10 | -0.4514 | -1.00 | 0.001953 |
| harp_k8_vs_tero | hazard_exposure | 10 | -0.0004 | 0.05 | 0.9219 |
| harp_k8_vs_tero | resilience_index | 10 | 0.1024 | 1.00 | 0.001953 |
| harp_k8_vs_tero | terminal_connectivity | 10 | 0.2300 | 1.00 | 0.001953 |
| harp_k8_vs_tero | demand_served | 10 | 0.1084 | 1.00 | 0.001953 |
| harp_k8_vs_tero | runtime_s | 10 | 0.7197 | 1.00 | 0.001953 |
| harp_k8_vs_tero | edges | 10 | -2.2000 | -0.15 | 0.7168 |
| harp_k8_vs_harp | TL_km | 10 | -2.8928 | -0.27 | 0.4922 |
| harp_k8_vs_harp | MD_stretch | 10 | 0.0357 | 0.67 | 0.06445 |
| harp_k8_vs_harp | AD_stretch | 10 | 0.0030 | 0.24 | 0.5566 |
| harp_k8_vs_harp | FT_length | 10 | -0.0681 | -0.56 | 0.1309 |
| harp_k8_vs_harp | hazard_exposure | 10 | 0.0015 | 0.24 | 0.5566 |
| harp_k8_vs_harp | resilience_index | 10 | 0.0101 | 0.67 | 0.06445 |
| harp_k8_vs_harp | terminal_connectivity | 10 | 0.0113 | 0.82 | 0.02734 |
| harp_k8_vs_harp | demand_served | 10 | 0.0120 | 1.00 | 0.01562 |
| harp_k8_vs_harp | runtime_s | 10 | 0.5434 | 0.96 | 0.003906 |
| harp_k8_vs_harp | edges | 10 | -12.2000 | -0.62 | 0.08789 |
| dynamic_auc_harp_full_vs_tero | service_auc | 5 | 0.0935 ± 0.0000 |  | 0.0625 |
| dynamic_auc_harp_k8_vs_tero | service_auc | 5 | 0.0964 ± 0.0000 |  | 0.0625 |
