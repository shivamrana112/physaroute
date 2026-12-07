import json
from functools import cached_property

import numpy as np
import scipy.sparse as sp

from physaroute import config


class RoadNetwork:
    def __init__(self, data):
        self.data = data
        self.meta = data["meta"]
        self.n = len(data["nodes"])
        self.x = np.array([p["x"] for p in data["nodes"]])
        self.y = np.array([p["y"] for p in data["nodes"]])
        self.z = np.array([p["z"] for p in data["nodes"]])
        e = data["edges"]
        self.u = np.array([r["u"] for r in e], dtype=np.int64)
        self.v = np.array([r["v"] for r in e], dtype=np.int64)
        self.length = np.array([r["length"] for r in e], dtype=float)
        self.hazard = np.array([r["hazard"] for r in e], dtype=float)
        self.onset = np.array([r["onset"] for r in e], dtype=float)
        self.m = len(e)
        t = data["terminals"]
        self.term_node = np.array([r["node"] for r in t], dtype=np.int64)
        self.term_kind = np.array([r["kind"] for r in t])
        self.term_weight = np.array([float(r["weight"]) for r in t])
        self.demand_idx = np.where(self.term_kind == "demand")[0]
        self.hospital_idx = np.where(self.term_kind == "hospital")[0]

    @classmethod
    def load(cls, city=None, path=None):
        path = path or config.processed_path(city)
        return cls(json.loads(path.read_text(encoding="utf-8")))

    @property
    def city(self):
        return self.meta.get("city_id")

    @cached_property
    def incidence(self):
        rows = np.r_[np.arange(self.m), np.arange(self.m)]
        cols = np.r_[self.u, self.v]
        vals = np.r_[np.ones(self.m), -np.ones(self.m)]
        return sp.csr_matrix((vals, (rows, cols)), shape=(self.m, self.n))

    def flooded(self, level):
        return self.onset < level

    def adjacency(self, mask=None, weight=None):
        mask = np.ones(self.m, bool) if mask is None else mask
        w = self.length if weight is None else weight
        u, v, ww = self.u[mask], self.v[mask], w[mask]
        a = sp.coo_matrix((np.r_[ww, ww], (np.r_[u, v], np.r_[v, u])), shape=(self.n, self.n))
        return a.tocsr()

    def flood_levels(self, k=24, q_hi=0.6):
        lo = float(np.min(self.onset))
        hi = float(np.quantile(self.onset, q_hi))
        return np.linspace(lo, hi, k)
