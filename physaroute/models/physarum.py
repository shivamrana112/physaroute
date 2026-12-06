from dataclasses import dataclass, asdict

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree


@dataclass
class PhysarumParams:
    mu: float = 1.8
    I0: float = 2.0
    decay: float = 1.0
    dt: float = 0.05
    iterations: int = 1200
    k_sources: int = 1
    pattern: str = "pair"
    alpha_hazard: float = 0.0
    demand_flow: bool = False
    gravity_km: float = 6.0
    transfer_prob: float = 0.2
    recovery: str = "continue"
    boost: float = 0.005
    boost_radius_km: float = 3.0
    D0: float = 1.0
    D_min: float = 1e-6
    D_exist: float = 1e-4
    threshold: float = 1e-2
    seed: int = 0

    def to_dict(self):
        return asdict(self)


def tero_params(**kw):
    base = dict(k_sources=1, pattern="pair", alpha_hazard=0.0, demand_flow=False, recovery="continue")
    base.update(kw)
    return PhysarumParams(**base)


def harp_params(**kw):
    base = dict(k_sources=4, alpha_hazard=3.0, demand_flow=True, recovery="boost")
    base.update(kw)
    return PhysarumParams(**base)


class PhysarumSolver:
    def __init__(self, net, params: PhysarumParams):
        self.net = net
        self.p = params
        self.rng = np.random.default_rng(params.seed)
        self.alive = np.ones(net.m, bool)
        self.D = np.full(net.m, params.D0)
        self.t = 0
        lnorm = net.length / net.length.mean()
        self.leff = lnorm * (1.0 + params.alpha_hazard * net.hazard)
        self.B = net.incidence.tocsc()
        self.BT = self.B.T.tocsr()
        self.mid = np.c_[(net.x[net.u] + net.x[net.v]) / 2, (net.y[net.u] + net.y[net.v]) / 2]
        tx, ty = net.x[net.term_node], net.y[net.term_node]
        self.term_dist_km = np.hypot(tx[:, None] - tx[None, :], ty[:, None] - ty[None, :]) / 1000
        self.edge_of = {}
        for e, (a, b) in enumerate(zip(net.u, net.v)):
            self.edge_of[(int(a), int(b))] = e
            self.edge_of[(int(b), int(a))] = e
        self.history = []
        self._refresh_active_terminals()

    def _refresh_active_terminals(self):
        net = self.net
        ncomp, lab = connected_components(net.adjacency(self.alive), directed=False)
        tl = lab[net.term_node]
        main = int(np.argmax(np.bincount(tl, minlength=ncomp)))
        self.term_active = tl == main
        self.active_demand = net.demand_idx[self.term_active[net.demand_idx]]
        self.active_hosp = net.hospital_idx[self.term_active[net.hospital_idx]]
        self.active_all = np.where(self.term_active)[0]

    def _rhs(self):
        net, p, rng = self.net, self.p, self.rng
        b = np.zeros((net.n, p.k_sources))
        for c in range(p.k_sources):
            if p.demand_flow and len(self.active_demand) and len(self.active_hosp):
                if rng.random() < p.transfer_prob and len(self.active_hosp) > 1:
                    s, k = rng.choice(self.active_hosp, 2, replace=False)
                    b[net.term_node[s], c] += p.I0
                    b[net.term_node[k], c] -= p.I0
                    continue
                w = net.term_weight[self.active_demand]
                s = rng.choice(self.active_demand, p=w / w.sum())
                cap = net.term_weight[self.active_hosp]
                share = cap * np.exp(-self.term_dist_km[s, self.active_hosp] / p.gravity_km)
                share = share / share.sum()
                b[net.term_node[s], c] += p.I0
                np.add.at(b[:, c], net.term_node[self.active_hosp], -p.I0 * share)
            elif p.pattern == "all_sinks":
                s = rng.choice(self.active_all)
                others = self.active_all[self.active_all != s]
                b[net.term_node[s], c] += p.I0
                np.add.at(b[:, c], net.term_node[others], -p.I0 / len(others))
            else:
                s, k = rng.choice(self.active_all, 2, replace=False)
                b[net.term_node[s], c] += p.I0
                b[net.term_node[k], c] -= p.I0
        return b

    def step(self):
        net, p = self.net, self.p
        g = np.where(self.alive, self.D / self.leff, 0.0)
        lap = (self.BT @ sp.diags(g) @ self.B).tocsc()
        lap = lap + sp.identity(net.n, format="csc") * (1e-9 * max(g.mean(), 1e-12))
        pot = splu(lap).solve(self._rhs())
        q = g[:, None] * (self.B @ pot)
        aq = np.abs(q)
        f = np.mean(aq ** p.mu / (1.0 + aq ** p.mu), axis=1)
        newD = np.maximum(self.D + p.dt * (f - p.decay * self.D), p.D_min)
        newD[~self.alive] = 0.0
        change = float(np.abs(newD - self.D).sum() / max(self.D.sum(), 1e-12))
        self.D = newD
        self.t += 1
        thick = self.thick_mask()
        self.history.append({"t": self.t, "change": change, "edges": int(thick.sum()),
                             "TL_km": float(net.length[thick].sum() / 1000), "flux_max": float(aq.max())})
        return q

    def run(self, iterations=None, callback=None):
        for _ in range(iterations or self.p.iterations):
            self.step()
            if callback:
                callback(self)
        return self

    def thick_mask(self):
        return self.alive & (self.D > self.p.threshold)

    def network_mask(self, repair=True):
        net, p = self.net, self.p
        mask = self.thick_mask()
        if not repair:
            return mask
        tnodes = net.term_node[self.term_active]
        _, lab = connected_components(net.adjacency(mask), directed=False)
        counts = np.bincount(lab[tnodes], minlength=lab.max() + 1)
        main = int(np.argmax(counts))
        if counts[main] > 1:
            in_main = lab == main
        else:
            in_main = np.zeros(net.n, bool)
            in_main[tnodes[0]] = True
        missing = tnodes[~in_main[tnodes]]
        if not len(missing):
            return mask
        exist = self.alive & (self.D >= p.D_exist)
        w = np.where(exist, self.leff / np.maximum(self.D, p.D_min), 0.0)
        adj = net.adjacency(exist, weight=w)
        src = np.where(in_main)[0]
        dist, pred, _ = dijkstra(adj, directed=False, indices=src, min_only=True, return_predecessors=True)
        mask = mask.copy()
        for t in missing:
            if not np.isfinite(dist[t]):
                continue
            cur = int(t)
            while not in_main[cur]:
                prv = int(pred[cur])
                if prv < 0:
                    break
                mask[self.edge_of[(prv, cur)]] = True
                cur = prv
        return mask

    def fail(self, failed):
        failed = failed & self.alive
        if not failed.any():
            return 0
        self.alive &= ~failed
        self.D[failed] = 0.0
        p = self.p
        if p.recovery == "cold":
            self.D[self.alive] = p.D0
        elif p.recovery == "boost":
            d, _ = cKDTree(self.mid[failed]).query(self.mid, k=1)
            near = (d / 1000 <= p.boost_radius_km) & self.alive
            self.D = np.where(near, np.maximum(self.D, p.boost), self.D)
        self._refresh_active_terminals()
        return int(failed.sum())
