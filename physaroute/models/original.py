import random
import sys
import time

import numpy as np
import pandas as pd
from scipy.sparse.csgraph import dijkstra

from physaroute import config
from physaroute.models.baselines import edge_index, path_edges


def _import_original():
    path = str(config.ORIGINAL_REPO)
    if path not in sys.path:
        sys.path.insert(0, path)
    import matplotlib
    matplotlib.use("Agg")
    from slime.dish import Dish
    return Dish


def lattice_foods(net, scale=1e3, margin=10):
    t = net.data["terminals"]
    lon = np.array([r["lon"] for r in t])
    lat = np.array([r["lat"] for r in t])
    x = ((lon - lon.min()) * scale).astype(int) + margin
    y = ((lat - lat.min()) * scale).astype(int) + margin
    rows, owner, seen = [], {}, {}
    for i, (a, b) in enumerate(zip(x, y)):
        key = (int(a), int(b))
        if key in seen:
            owner[i] = seen[key]
            continue
        seen[key] = i
        owner[i] = i
        rows.append({"id": i, "x": int(a), "y": int(b), "value": 4})
    df = pd.DataFrame(rows).set_index("id")
    shape = (int(x.max()) + margin, int(y.max()) + margin)
    return df, shape, owner


class OriginalRun:
    def __init__(self, net, seed=0, decay=0.2, scale=1e3):
        self.net = net
        self.seed = seed
        random.seed(seed)
        np.random.seed(seed)
        Dish = _import_original()
        self.foods, self.shape, self.owner = lattice_foods(net, scale)
        cx, cy = self.foods.x.mean(), self.foods.y.mean()
        start_id = int(((self.foods.x - cx) ** 2 + (self.foods.y - cy) ** 2).idxmin())
        self.start_id = start_id
        start_loc = (int(self.foods.at[start_id, "x"]), int(self.foods.at[start_id, "y"]))
        self.dish = Dish(dish_shape=self.shape, foods=self.foods, start_loc=start_loc,
                         mould_shape=(5, 5), init_mould_coverage=1, decay=decay)
        self.steps = 0
        self.stopped_early = False
        self.error = None
        self.elapsed = 0.0

    @property
    def n_foods(self):
        return len(self.foods)

    def reached(self):
        return len(self.dish.mould.get_reached_food_ids())

    def done(self):
        return self.reached() >= self.n_foods or self.error is not None

    def step(self, n=1):
        t0 = time.perf_counter()
        for _ in range(n):
            if self.done():
                break
            try:
                self.dish.mould.evolve()
            except Exception as exc:
                self.error = f"{type(exc).__name__}: {exc}"
                break
            self.steps += 1
        self.elapsed += time.perf_counter() - t0

    def run(self, max_steps=1500, patience=None):
        best, since = -1, 0
        while not self.done() and self.steps < max_steps:
            self.step(1)
            r = self.reached()
            if r > best:
                best, since = r, 0
            else:
                since += 1
            if patience and since >= patience:
                self.stopped_early = True
                break
        return self

    def pheromone(self):
        lat = self.dish.get_lattice()
        out = np.zeros(lat.shape, dtype=float)
        for idx in np.ndindex(lat.shape):
            out[idx] = lat[idx].pheromone
        return out

    def food_edges(self):
        return [(int(a), int(b)) for a, b in self.dish.get_food_graph().edges()]

    def road_mask(self):
        net = self.net
        eid = edge_index(net)
        terms = net.term_node
        _, pred = dijkstra(net.adjacency(), directed=False, indices=terms, return_predecessors=True)
        mask = np.zeros(net.m, bool)
        for a, b in self.food_edges():
            if a < 0 or b < 0:
                continue
            pe = path_edges(net, pred[a], int(terms[a]), int(terms[b]), eid)
            if pe:
                mask[pe] = True
        for i, o in self.owner.items():
            if o != i:
                pe = path_edges(net, pred[o], int(terms[o]), int(terms[i]), eid)
                if pe:
                    mask[pe] = True
        return mask

    def stats(self):
        m = self.dish.mould
        return {
            "steps": self.steps, "reached": self.reached(), "stopped_early": self.stopped_early, "n_foods": self.n_foods,
            "error": self.error, "elapsed_s": self.elapsed,
            "lattice_shape": list(self.shape),
            "avg_ph": [float(x) if np.isfinite(x) else None for x in m.get_avg_ph()],
            "agents": m.get_total_num(), "active": m.get_total_active_num(),
            "coverage": m.get_coverage_ratio(), "reached_series": m.get_total_reached_foods(),
            "food_edges": self.food_edges(),
        }
