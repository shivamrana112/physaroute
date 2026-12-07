# Cross-city results

Built from 427 stored runs in 5 cities. Values are means over seeds; per-city intervals are in each city's own report.

## Delhi

| Method | TL_km | AD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 426 | 1.249 | 0.271 | 0.242 | 0.972 | 1.000 |
| Tero 2010 Physarum solver | 364 | 1.109 | 0.723 | 0.261 | 0.839 | 0.732 |
| HARP (proposed) | 355 | 1.071 | 0.522 | 0.256 | 0.907 | 0.887 |
| HARP, k = 8 | 357 | 1.080 | 0.479 | 0.256 | 0.953 | 0.961 |
| Steiner tree (Mehlhorn) | 333 | 1.136 | 0.000 | 0.260 | 0.968 | 1.000 |
| Hazard-weighted Steiner | 338 | 1.112 | 0.000 | 0.240 | 0.979 | 1.000 |
| Steiner + bridge augmentation | 598 | 1.053 | 0.991 | 0.253 | 0.982 | 1.000 |
| Terminal MST (metric closure) | 333 | 1.136 | 0.000 | 0.260 | 0.968 | 1.000 |
| Dijkstra nearest-hospital forest | 240 | 1.000 | 0.000 | 0.278 | 0.955 | 0.013 |
| All-pairs Dijkstra union | 1332 | 1.000 | 0.988 | 0.276 | 0.997 | 1.000 |

## Mumbai

| Method | TL_km | AD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 302 | 1.125 | 0.285 | 0.304 | 0.954 | 1.000 |
| Tero 2010 Physarum solver | 288 | 1.220 | 0.759 | 0.299 | 0.904 | 0.815 |
| HARP (proposed) | 282 | 1.182 | 0.379 | 0.209 | 0.974 | 0.983 |
| HARP, k = 8 | 280 | 1.165 | 0.364 | 0.206 | 0.987 | 0.999 |
| Steiner tree (Mehlhorn) | 249 | 1.111 | 0.000 | 0.282 | 0.953 | 1.000 |
| Hazard-weighted Steiner | 258 | 1.124 | 0.000 | 0.215 | 0.985 | 1.000 |
| Steiner + bridge augmentation | 424 | 1.066 | 0.996 | 0.326 | 0.976 | 1.000 |
| Terminal MST (metric closure) | 249 | 1.111 | 0.000 | 0.282 | 0.953 | 1.000 |
| Dijkstra nearest-hospital forest | 107 | 1.000 | 0.000 | 0.240 | 0.904 | 0.010 |
| All-pairs Dijkstra union | 903 | 1.000 | 0.989 | 0.299 | 1.000 | 1.000 |

## Bengaluru

| Method | TL_km | AD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 382 | 1.056 | 0.318 | 0.115 | 0.991 | 1.000 |
| Tero 2010 Physarum solver | 349 | 1.062 | 0.630 | 0.113 | 0.894 | 0.766 |
| HARP (proposed) | 343 | 1.051 | 0.247 | 0.111 | 0.986 | 0.985 |
| HARP, k = 8 | 340 | 1.054 | 0.179 | 0.113 | 0.996 | 0.996 |
| Steiner tree (Mehlhorn) | 320 | 1.041 | 0.000 | 0.114 | 0.994 | 1.000 |
| Hazard-weighted Steiner | 318 | 1.038 | 0.000 | 0.113 | 0.996 | 1.000 |
| Steiner + bridge augmentation | 609 | 1.023 | 0.954 | 0.120 | 0.998 | 1.000 |
| Terminal MST (metric closure) | 320 | 1.041 | 0.000 | 0.114 | 0.994 | 1.000 |
| Dijkstra nearest-hospital forest | 94 | 1.000 | 0.000 | 0.237 | 0.980 | 0.006 |
| All-pairs Dijkstra union | 1097 | 1.000 | 0.965 | 0.160 | 1.000 | 1.000 |

## Hyderabad

| Method | TL_km | AD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 224 | 1.050 | 0.543 | 0.361 | 0.986 | 0.986 |
| Tero 2010 Physarum solver | 226 | 1.117 | 0.740 | 0.338 | 0.976 | 0.908 |
| HARP (proposed) | 207 | 1.051 | 0.376 | 0.302 | 0.998 | 1.000 |
| HARP, k = 8 | 204 | 1.042 | 0.332 | 0.299 | 0.998 | 1.000 |
| Steiner tree (Mehlhorn) | 186 | 1.023 | 0.000 | 0.347 | 0.998 | 1.000 |
| Hazard-weighted Steiner | 194 | 1.030 | 0.000 | 0.298 | 0.996 | 1.000 |
| Steiner + bridge augmentation | 357 | 1.020 | 0.992 | 0.298 | 0.999 | 1.000 |
| Terminal MST (metric closure) | 186 | 1.023 | 0.000 | 0.347 | 0.998 | 1.000 |
| Dijkstra nearest-hospital forest | 63 | 1.000 | 0.000 | 0.414 | 0.967 | 0.010 |
| All-pairs Dijkstra union | 738 | 1.000 | 0.991 | 0.310 | 1.000 | 1.000 |

## Chennai

| Method | TL_km | AD_stretch | FT_length | hazard_exposure | resilience_index | terminal_connectivity |
|---|---|---|---|---|---|---|
| Original SlimeMould (lattice CA) | 206 | 1.093 | 0.309 | 0.207 | 0.988 | 1.000 |
| Tero 2010 Physarum solver | 202 | 1.046 | 0.769 | 0.274 | 0.929 | 0.865 |
| HARP (proposed) | 185 | 1.065 | 0.399 | 0.199 | 0.996 | 0.996 |
| HARP, k = 8 | 186 | 1.041 | 0.425 | 0.201 | 0.998 | 1.000 |
| Steiner tree (Mehlhorn) | 167 | 1.047 | 0.000 | 0.229 | 0.993 | 1.000 |
| Hazard-weighted Steiner | 170 | 1.044 | 0.000 | 0.201 | 0.996 | 1.000 |
| Steiner + bridge augmentation | 303 | 1.031 | 0.980 | 0.269 | 0.995 | 1.000 |
| Terminal MST (metric closure) | 167 | 1.047 | 0.000 | 0.229 | 0.993 | 1.000 |
| Dijkstra nearest-hospital forest | 81 | 1.000 | 0.000 | 0.121 | 0.984 | 0.020 |
| All-pairs Dijkstra union | 599 | 1.000 | 0.984 | 0.273 | 0.999 | 1.000 |

## Pooled paired tests (city × seed pairs)

| Comparison | Metric | n | Mean diff (2nd − 1st) | wins/losses | p |
|---|---|---|---|---|---|
| harp_vs_tero | TL_km | 50 | -11.5070 | 11/39 | 2e-07 |
| harp_vs_tero | MD_stretch | 50 | 0.0863 | 50/0 | 1.78e-15 |
| harp_vs_tero | AD_stretch | 50 | -0.0269 | 14/36 | 0.00912 |
| harp_vs_tero | FT_length | 50 | -0.3396 | 0/50 | 1.78e-15 |
| harp_vs_tero | hazard_exposure | 50 | -0.0417 | 5/45 | 8.01e-10 |
| harp_vs_tero | resilience_index | 50 | 0.0637 | 50/0 | 1.78e-15 |
| harp_vs_tero | terminal_connectivity | 50 | 0.1530 | 50/0 | 7.53e-10 |
| harp_vs_tero | demand_served | 50 | 0.0577 | 47/0 | 2.37e-09 |
| harp_vs_tero | runtime_s | 50 | 0.2705 | 40/10 | 0.000231 |
| harp_vs_tero | edges | 50 | 10.4200 | 24/26 | 0.385 |
| harp_k8_vs_tero | TL_km | 50 | -12.4669 | 8/42 | 8.86e-10 |
| harp_k8_vs_tero | MD_stretch | 50 | 0.0943 | 50/0 | 1.78e-15 |
| harp_k8_vs_tero | AD_stretch | 50 | -0.0346 | 15/35 | 0.00165 |
| harp_k8_vs_tero | FT_length | 50 | -0.3686 | 0/50 | 1.78e-15 |
| harp_k8_vs_tero | hazard_exposure | 50 | -0.0420 | 9/41 | 1.93e-09 |
| harp_k8_vs_tero | resilience_index | 50 | 0.0782 | 50/0 | 1.78e-15 |
| harp_k8_vs_tero | terminal_connectivity | 50 | 0.1740 | 50/0 | 7.52e-10 |
| harp_k8_vs_tero | demand_served | 50 | 0.0737 | 47/0 | 2.37e-09 |
| harp_k8_vs_tero | runtime_s | 50 | 0.8380 | 46/4 | 1.51e-07 |
| harp_k8_vs_tero | edges | 50 | 9.4000 | 25/25 | 0.454 |
| harp_k8_vs_harp | TL_km | 50 | -0.9600 | 23/27 | 0.314 |
| harp_k8_vs_harp | MD_stretch | 50 | 0.0080 | 28/22 | 0.121 |
| harp_k8_vs_harp | AD_stretch | 50 | -0.0078 | 17/33 | 0.0555 |
| harp_k8_vs_harp | FT_length | 50 | -0.0290 | 20/30 | 0.0196 |
| harp_k8_vs_harp | hazard_exposure | 50 | -0.0003 | 22/28 | 0.723 |
| harp_k8_vs_harp | resilience_index | 50 | 0.0144 | 32/10 | 9.83e-06 |
| harp_k8_vs_harp | terminal_connectivity | 50 | 0.0210 | 28/2 | 5.08e-06 |
| harp_k8_vs_harp | demand_served | 50 | 0.0160 | 27/1 | 4.08e-06 |
| harp_k8_vs_harp | runtime_s | 50 | 0.5674 | 45/5 | 9.77e-09 |
| harp_k8_vs_harp | edges | 50 | -1.0200 | 23/26 | 0.647 |
| harp_full_vs_tero | rising-flood service | 25 | 0.0472 | 25/0 | 5.96e-08 |
| harp_k8_vs_tero | rising-flood service | 25 | 0.0575 | 25/0 | 5.96e-08 |
