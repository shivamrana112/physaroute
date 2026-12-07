# Generated results tables: Delhi

Built from 95 stored runs. Values are mean ± 95% t-interval over seeds.

## Main comparison

| Method | n | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity | runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 3 | 425.7 ± 9.2 | 1.249 ± 0.197 | 1.622 ± 0.084 | 0.271 ± 0.022 | 0.242 ± 0.010 | 0.972 ± 0.002 | 1.000 ± 0.000 | 266.7 ± 419.3 |
| Tero 2010 Physarum solver | 10 | 364.4 ± 8.7 | 1.109 ± 0.025 | 1.176 ± 0.014 | 0.723 ± 0.043 | 0.261 ± 0.005 | 0.839 ± 0.025 | 0.732 ± 0.032 | 8.3 ± 0.3 |
| HARP (proposed) | 10 | 354.7 ± 7.5 | 1.071 ± 0.017 | 1.279 ± 0.017 | 0.522 ± 0.035 | 0.256 ± 0.004 | 0.907 ± 0.009 | 0.887 ± 0.016 | 8.7 ± 0.3 |
| Steiner tree (Mehlhorn) | 1 | 333.2 ± 0.0 | 1.136 ± 0.000 | 1.995 ± 0.000 | 0.000 ± 0.000 | 0.260 ± 0.000 | 0.968 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Hazard-weighted Steiner | 1 | 337.5 ± 0.0 | 1.112 ± 0.000 | 1.956 ± 0.000 | 0.000 ± 0.000 | 0.240 ± 0.000 | 0.979 ± 0.000 | 1.000 ± 0.000 | 0.1 ± 0.0 |
| Steiner + bridge augmentation | 1 | 597.5 ± 0.0 | 1.053 ± 0.000 | 1.405 ± 0.000 | 0.991 ± 0.000 | 0.253 ± 0.000 | 0.982 ± 0.000 | 1.000 ± 0.000 | 3.2 ± 0.0 |
| All-pairs Dijkstra union | 1 | 1332.2 ± 0.0 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.988 ± 0.000 | 0.276 ± 0.000 | 0.997 ± 0.000 | 1.000 ± 0.000 | 0.8 ± 0.0 |
| Dijkstra nearest-hospital forest | 1 | 239.8 ± 0.0 | 1.000 ± 0.000 | 0.168 ± 0.000 | 0.000 ± 0.000 | 0.278 ± 0.000 | 0.955 ± 0.000 | 0.013 ± 0.000 | 0.2 ± 0.0 |
| Terminal MST (metric closure) | 1 | 333.2 ± 0.0 | 1.136 ± 0.000 | 1.995 ± 0.000 | 0.000 ± 0.000 | 0.260 ± 0.000 | 0.968 ± 0.000 | 1.000 ± 0.000 | 0.2 ± 0.0 |

## Dynamic rising flood

| Strategy | n | mean service | worst service | thick-tube service | mean km during flood | mean recovery iters | unrecovered stages |
|---|---|---|---|---|---|---|---|
| tero | 5 | 0.875 ± 0.005 | 0.802 ± 0.018 | 0.618 ± 0.016 | 289.2 ± 5.1 | 7.7 | 0/25 |
| harp_k8 | 5 | 0.981 ± 0.002 | 0.954 ± 0.006 | 0.516 ± 0.013 | 283.2 ± 1.9 | 2.2 | 0/25 |
| harp_full | 5 | 0.945 ± 0.005 | 0.893 ± 0.019 | 0.531 ± 0.006 | 279.6 ± 3.7 | 1.9 | 0/25 |
| no_hazard | 3 | 0.946 ± 0.013 | 0.887 ± 0.047 | 0.552 ± 0.027 | 282.7 ± 10.3 | 11.2 | 0/15 |
| no_demand | 3 | 0.984 ± 0.002 | 0.956 ± 0.009 | 0.641 ± 0.028 | 305.0 ± 2.4 | 5.1 | 1/15 |
| no_multisource | 3 | 0.819 ± 0.013 | 0.728 ± 0.040 | 0.482 ± 0.062 | 272.0 ± 5.5 | 3.2 | 0/15 |
| no_boost | 3 | 0.936 ± 0.010 | 0.867 ± 0.070 | 0.541 ± 0.010 | 278.1 ± 8.2 | 0.5 | 0/15 |
| cold_restart | 3 | 0.994 ± 0.001 | 0.950 ± 0.013 | 0.666 ± 0.003 | 876.3 ± 5.9 | 0.0 | 0/15 |
| steiner | 1 | 0.975 ± 0.000 | 0.944 ± 0.000 | 0.975 ± 0.000 | 255.6 ± 0.0 |  | static |
| steiner_hazard | 1 | 0.985 ± 0.000 | 0.952 ± 0.000 | 0.985 ± 0.000 | 264.5 ± 0.0 |  | static |
| steiner_aug | 1 | 0.981 ± 0.000 | 0.960 ± 0.000 | 0.981 ± 0.000 | 462.2 ± 0.0 |  | static |
| sp_union | 1 | 0.998 ± 0.000 | 0.990 ± 0.000 | 0.998 ± 0.000 | 999.1 ± 0.0 |  | static |
| steiner_resolve | 1 | 0.992 ± 0.000 | 0.968 ± 0.000 | 0.992 ± 0.000 | 262.6 ± 0.0 |  | static |

## Ablation (static)

| Variant | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|
| harp_full | 351.0 ± 15.5 | 1.053 ± 0.066 | 1.267 ± 0.031 | 0.518 ± 0.063 | 0.257 ± 0.003 | 0.896 ± 0.033 | 0.875 ± 0.066 |
| no_hazard | 352.2 ± 31.3 | 1.045 ± 0.054 | 1.236 ± 0.087 | 0.567 ± 0.150 | 0.268 ± 0.006 | 0.898 ± 0.005 | 0.884 ± 0.017 |
| no_demand | 386.4 ± 4.0 | 1.112 ± 0.038 | 1.214 ± 0.089 | 0.684 ± 0.078 | 0.253 ± 0.005 | 0.963 ± 0.037 | 0.961 ± 0.038 |
| no_multisource | 323.6 ± 30.8 | 1.001 ± 0.141 | 1.305 ± 0.037 | 0.509 ± 0.123 | 0.241 ± 0.026 | 0.749 ± 0.083 | 0.664 ± 0.108 |

## Sensitivity (HARP, 3 seeds)

| Parameter | Value | TL_km | AD_stretch | MD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|---|---|
| alpha_hazard | 0.0 | 352.2 ± 31.3 | 1.045 ± 0.054 | 1.236 ± 0.087 | 0.567 ± 0.150 | 0.268 ± 0.006 | 0.898 ± 0.005 | 0.884 ± 0.017 |
| alpha_hazard | 1.0 | 347.6 ± 16.6 | 1.060 ± 0.132 | 1.269 ± 0.072 | 0.532 ± 0.177 | 0.260 ± 0.013 | 0.898 ± 0.024 | 0.877 ± 0.035 |
| alpha_hazard | 3.0 | 351.0 ± 15.5 | 1.053 ± 0.066 | 1.267 ± 0.031 | 0.518 ± 0.063 | 0.257 ± 0.003 | 0.896 ± 0.033 | 0.875 ± 0.066 |
| alpha_hazard | 6.0 | 351.2 ± 38.2 | 1.079 ± 0.064 | 1.276 ± 0.098 | 0.514 ± 0.152 | 0.248 ± 0.018 | 0.900 ± 0.048 | 0.875 ± 0.070 |
| alpha_hazard | 10.0 | 349.5 ± 29.8 | 1.095 ± 0.097 | 1.301 ± 0.072 | 0.490 ± 0.158 | 0.249 ± 0.011 | 0.895 ± 0.034 | 0.865 ± 0.056 |
| k_sources | 1 | 323.6 ± 30.8 | 1.001 ± 0.141 | 1.305 ± 0.037 | 0.509 ± 0.123 | 0.241 ± 0.026 | 0.749 ± 0.083 | 0.664 ± 0.108 |
| k_sources | 2 | 341.6 ± 14.2 | 1.122 ± 0.038 | 1.322 ± 0.055 | 0.486 ± 0.118 | 0.250 ± 0.010 | 0.830 ± 0.054 | 0.784 ± 0.069 |
| k_sources | 4 | 351.0 ± 15.5 | 1.053 ± 0.066 | 1.267 ± 0.031 | 0.518 ± 0.063 | 0.257 ± 0.003 | 0.896 ± 0.033 | 0.875 ± 0.066 |
| k_sources | 8 | 349.8 ± 9.1 | 1.084 ± 0.042 | 1.299 ± 0.042 | 0.439 ± 0.064 | 0.251 ± 0.018 | 0.950 ± 0.019 | 0.948 ± 0.036 |

## Paired Wilcoxon tests

| Comparison | Metric | n | Mean diff (2nd − 1st) | rank-biserial r | p |
|---|---|---|---|---|---|
| harp_vs_tero | TL_km | 10 | -9.7430 | -0.60 | 0.1055 |
| harp_vs_tero | MD_stretch | 10 | 0.1028 | 1.00 | 0.001953 |
| harp_vs_tero | AD_stretch | 10 | -0.0378 | -0.75 | 0.03711 |
| harp_vs_tero | FT_length | 10 | -0.2016 | -1.00 | 0.001953 |
| harp_vs_tero | hazard_exposure | 10 | -0.0057 | -0.49 | 0.1934 |
| harp_vs_tero | resilience_index | 10 | 0.0680 | 1.00 | 0.001953 |
| harp_vs_tero | terminal_connectivity | 10 | 0.1547 | 1.00 | 0.001953 |
| harp_vs_tero | demand_served | 10 | 0.0724 | 1.00 | 0.001953 |
| harp_vs_tero | runtime_s | 10 | 0.4776 | 0.78 | 0.02734 |
| harp_vs_tero | edges | 10 | -0.3000 | 0.05 | 0.9219 |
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
| harp_k8_vs_tero | TL_km | 10 | -7.8938 | -0.49 | 0.1934 |
| harp_k8_vs_tero | MD_stretch | 10 | 0.1080 | 1.00 | 0.001953 |
| harp_k8_vs_tero | AD_stretch | 10 | -0.0292 | -0.67 | 0.06445 |
| harp_k8_vs_tero | FT_length | 10 | -0.2443 | -1.00 | 0.001953 |
| harp_k8_vs_tero | hazard_exposure | 10 | -0.0048 | -0.53 | 0.1602 |
| harp_k8_vs_tero | resilience_index | 10 | 0.1139 | 1.00 | 0.001953 |
| harp_k8_vs_tero | terminal_connectivity | 10 | 0.2286 | 1.00 | 0.001953 |
| harp_k8_vs_tero | demand_served | 10 | 0.1229 | 1.00 | 0.001953 |
| harp_k8_vs_tero | runtime_s | 10 | 1.3795 | 1.00 | 0.001953 |
| harp_k8_vs_tero | edges | 10 | 24.5000 | 0.64 | 0.08398 |
| harp_k8_vs_harp | TL_km | 10 | 1.8492 | 0.16 | 0.6953 |
| harp_k8_vs_harp | MD_stretch | 10 | 0.0052 | 0.31 | 0.4316 |
| harp_k8_vs_harp | AD_stretch | 10 | 0.0086 | 0.35 | 0.375 |
| harp_k8_vs_harp | FT_length | 10 | -0.0427 | -0.67 | 0.06445 |
| harp_k8_vs_harp | hazard_exposure | 10 | 0.0010 | 0.02 | 1 |
| harp_k8_vs_harp | resilience_index | 10 | 0.0459 | 1.00 | 0.001953 |
| harp_k8_vs_harp | terminal_connectivity | 10 | 0.0739 | 1.00 | 0.001953 |
| harp_k8_vs_harp | demand_served | 10 | 0.0505 | 1.00 | 0.001953 |
| harp_k8_vs_harp | runtime_s | 10 | 0.9018 | 1.00 | 0.001953 |
| harp_k8_vs_harp | edges | 10 | 24.8000 | 0.67 | 0.06445 |
| dynamic_auc_harp_full_vs_tero | service_auc | 5 | 0.0693 ± 0.0000 |  | 0.0625 |
| dynamic_auc_harp_k8_vs_tero | service_auc | 5 | 0.1054 ± 0.0000 |  | 0.0625 |
