import numpy as np
import networkx as nx
from scipy.sparse.csgraph import dijkstra, connected_components


def prune(net, mask):
    mask = mask.copy()
    terms = set(net.term_node.tolist())
    while True:
        deg = np.bincount(np.r_[net.u[mask], net.v[mask]], minlength=net.n)
        leaf = (deg == 1)
        leaf[list(terms)] = False
        drop = mask & (leaf[net.u] | leaf[net.v])
        if not drop.any():
            break
        mask &= ~drop
    if mask.any():
        ncomp, lab = connected_components(net.adjacency(mask), directed=False)
        tl = np.bincount(lab[net.term_node], minlength=ncomp)
        good = tl >= 2
        mask &= good[lab[net.u]]
    return mask


def terminal_distances(net, mask, removed=None):
    m = mask if removed is None else mask & ~removed
    if not m.any():
        k = len(net.term_node)
        return np.full((k, k), np.inf)
    d = dijkstra(net.adjacency(m), directed=False, indices=net.term_node)
    return d[:, net.term_node]


def bridges_mask(net, mask):
    g = nx.Graph()
    idx = np.where(mask)[0]
    for e in idx:
        g.add_edge(int(net.u[e]), int(net.v[e]), e=int(e))
    out = np.zeros(net.m, bool)
    for a, b in nx.bridges(g):
        out[g[a][b]["e"]] = True
    return out


def access_distance(net, dmat):
    dh = dmat[np.ix_(net.demand_idx, net.hospital_idx)]
    best = dh.min(axis=1)
    w = net.term_weight[net.demand_idx]
    ok = np.isfinite(best)
    served = float(w[ok].sum() / w.sum())
    mean = float(np.average(best[ok], weights=w[ok])) if ok.any() else float("nan")
    return mean, served


def demand_reaching_hospital(net, mask):
    _, lab = connected_components(net.adjacency(mask), directed=False)
    hosp = set(lab[net.term_node[net.hospital_idx]].tolist())
    return np.array([l in hosp for l in lab[net.term_node[net.demand_idx]]])


def served_fraction(net, mask, alive):
    w = net.term_weight[net.demand_idx]
    sn = demand_reaching_hospital(net, mask & alive)
    sr = demand_reaching_hospital(net, alive)
    ref = float(w[sr].sum())
    return float(w[sn & sr].sum() / ref) if ref > 0 else 0.0


def flood_service_curve(net, mask, levels):
    return np.array([served_fraction(net, mask, ~net.flooded(lv)) for lv in levels])


class Reference:
    def __init__(self, net):
        full = np.ones(net.m, bool)
        self.dmat = terminal_distances(net, full)
        iu = np.triu_indices(len(net.term_node), 1)
        self.md = float(np.mean(self.dmat[iu]))
        self.ad, _ = access_distance(net, self.dmat)


def evaluate(net, mask, ref=None, levels=None, with_flood=True):
    ref = ref or Reference(net)
    mask = prune(net, mask)
    k = len(net.term_node)
    tl = float(net.length[mask].sum())
    dmat = terminal_distances(net, mask)
    iu = np.triu_indices(k, 1)
    pair = dmat[iu]
    conn = float(np.isfinite(pair).mean())
    md = float(np.mean(pair[np.isfinite(pair)])) if np.isfinite(pair).any() else float("nan")
    ad, served = access_distance(net, dmat)
    br = bridges_mask(net, mask) if mask.any() else np.zeros(net.m, bool)
    ft_len = 1.0 - float(net.length[br].sum() / tl) if tl > 0 else 0.0
    n_e = int(mask.sum())
    ft_cnt = 1.0 - float(br.sum() / n_e) if n_e else 0.0
    he = float(np.sum(net.length[mask] * net.hazard[mask]) / tl) if tl > 0 else 0.0
    res = {
        "TL_km": tl / 1000,
        "edges": n_e,
        "MD_km": md / 1000,
        "MD_stretch": md / ref.md,
        "AD_km": ad / 1000,
        "AD_stretch": ad / ref.ad,
        "terminal_connectivity": conn,
        "demand_served": served,
        "FT_length": ft_len,
        "FT_count": ft_cnt,
        "hazard_exposure": he,
    }
    if with_flood:
        levels = net.flood_levels() if levels is None else levels
        curve = flood_service_curve(net, mask, levels)
        res["flood_levels"] = [float(x) for x in levels]
        res["flood_service"] = curve.tolist()
        res["resilience_index"] = float(np.mean(curve))
    res["mask"] = np.where(mask)[0].tolist()
    return res
