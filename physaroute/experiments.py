import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from physaroute import config
from physaroute.metrics import Reference, evaluate, served_fraction
from physaroute.models import baselines
from physaroute.models.original import OriginalRun
from physaroute.models.physarum import PhysarumSolver, harp_params, tero_params
from physaroute.network import RoadNetwork

_NETS = {}


def net_ref(city=None):
    city = config.check_city(city)
    if city not in _NETS:
        net = RoadNetwork.load(city)
        _NETS[city] = (net, Reference(net))
    return _NETS[city]


def key_of(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:16]


def run_path(kind, cfg):
    return config.runs_dir(cfg["city"]) / f"{kind}_{key_of(cfg)}.json"


def cached(kind, cfg, fn):
    path = run_path(kind, cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    res = fn()
    res["config"] = cfg
    res["kind"] = kind
    res["created"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    path.write_text(json.dumps(res), encoding="utf-8")
    return res


STATIC = {
    "steiner": lambda net: baselines.steiner(net),
    "steiner_hazard": lambda net: baselines.steiner(net, net.length * (1 + 3.0 * net.hazard)),
    "steiner_aug": lambda net: baselines.steiner_augmented(net),
    "sp_union": lambda net: baselines.shortest_path_union(net),
    "access_spt": lambda net: baselines.shortest_path_union(net, pairs="access"),
    "mst": lambda net: baselines.mst_closure(net)[0],
}


def run_method(method, seed=0, overrides=None, city=None):
    overrides = overrides or {}
    city = config.check_city(city)
    cfg = {"city": city, "method": method, "seed": seed, "overrides": overrides}

    def go():
        net, ref = net_ref(city)
        t0 = time.perf_counter()
        extra = {}
        if method in STATIC:
            mask = STATIC[method](net)
        elif method == "original":
            r = OriginalRun(net, seed=seed, decay=overrides.get("decay", 0.2)).run(overrides.get("max_steps", 1500),
                                                                                    overrides.get("patience", 200))
            mask = r.road_mask()
            st = r.stats()
            extra = {"original": {k: st[k] for k in ("steps", "reached", "n_foods", "error", "food_edges", "stopped_early",
                                                     "agents", "coverage", "reached_series")}}
        else:
            maker = tero_params if method == "tero" else harp_params
            p = maker(seed=seed, **overrides)
            s = PhysarumSolver(net, p).run()
            mask = s.network_mask()
            extra = {"history": s.history[::5], "params": p.to_dict()}
        runtime = time.perf_counter() - t0
        res = evaluate(net, mask, ref)
        res["runtime_s"] = runtime
        res.update(extra)
        return res

    return cached("static", cfg, go)


def flood_schedule(net, stages=5):
    lv = net.flood_levels(k=stages + 1, q_hi=0.45)
    return [float(x) for x in lv[1:]]


def run_dynamic(method, seed=0, overrides=None, city=None, warmup=1200, per_stage=200, stages=5, sample_every=8):
    overrides = overrides or {}
    city = config.check_city(city)
    cfg = {"city": city, "method": method, "seed": seed, "overrides": overrides, "warmup": warmup,
           "per_stage": per_stage, "stages": stages}

    def go():
        net, _ = net_ref(city)
        levels = flood_schedule(net, stages)
        if method in STATIC:
            mask = STATIC[method](net)
            trace = []
            t = warmup
            for lv in levels:
                alive = ~net.flooded(lv)
                sf = served_fraction(net, mask, alive)
                for k in range(0, per_stage, sample_every):
                    trace.append({"t": t + k, "level": lv, "served": sf, "served_thick": sf, "TL_km": float(net.length[mask & alive].sum() / 1000)})
                t += per_stage
            return {"levels": levels, "trace": trace, "warmup": warmup, "per_stage": per_stage}
        if method == "steiner_resolve":
            trace = []
            t = warmup
            for lv in levels:
                alive = ~net.flooded(lv)
                sub = baselines.steiner_on_alive(net, alive)
                sf = served_fraction(net, sub, alive)
                for k in range(0, per_stage, sample_every):
                    trace.append({"t": t + k, "level": lv, "served": sf, "served_thick": sf, "TL_km": float(net.length[sub].sum() / 1000)})
                t += per_stage
            return {"levels": levels, "trace": trace, "warmup": warmup, "per_stage": per_stage}
        maker = tero_params if method == "tero" else harp_params
        p = maker(seed=seed, **overrides)
        s = PhysarumSolver(net, p)
        s.run(warmup)
        trace = []
        recovery = []
        for lv in levels:
            before = served_fraction(net, s.thick_mask(), s.alive)
            s.fail(net.flooded(lv))
            rec = None
            for k in range(per_stage):
                if k % sample_every == 0 or k == per_stage - 1:
                    mask = s.network_mask()
                    thick = s.thick_mask()
                    sf = served_fraction(net, mask, s.alive)
                    st = served_fraction(net, thick, s.alive)
                    trace.append({"t": s.t, "level": lv, "served": sf, "served_thick": st,
                                  "TL_km": float(net.length[mask].sum() / 1000)})
                    if rec is None and st >= 0.99 * before:
                        rec = k
                s.step()
            recovery.append(rec)
        return {"levels": levels, "trace": trace, "recovery_iters": recovery,
                "warmup": warmup, "per_stage": per_stage, "params": p.to_dict()}

    return cached("dynamic", cfg, go)


def _task(args):
    city, kind, method, seed, ov = args
    if kind == "static":
        return run_method(method, seed, ov, city)
    return run_dynamic(method, seed, ov, city)


def run_batch(tasks, workers=4):
    out = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(_task, t): t for t in tasks}
        for f in as_completed(futs):
            t = futs[f]
            try:
                out.append((t, f.result()))
                print("done", t, flush=True)
            except Exception as exc:
                print("FAILED", t, repr(exc), flush=True)
    return out


SEEDS = list(range(10))
ORIG_SEEDS = list(range(3))
DYN_SEEDS = list(range(5))
ABL_SEEDS = list(range(3))
SENS_SEEDS = list(range(3))
SENS_CITY = "delhi"

SENSITIVITY = {
    "alpha_hazard": [0.0, 1.0, 6.0, 10.0],
    "k_sources": [1, 2, 8],
}

TUNED = {"k_sources": 8}

ABLATION = {
    "harp_full": {},
    "no_hazard": {"alpha_hazard": 0.0},
    "no_demand": {"demand_flow": False},
    "no_multisource": {"k_sources": 1},
    "no_boost": {"recovery": "continue"},
    "cold_restart": {"recovery": "cold"},
}

GROUPS = ("main", "transfer", "dynamic", "ablation", "sensitivity")


def plan(which="all", cities=None):
    cities = [config.check_city(c) for c in (cities or config.CITIES)]
    groups = GROUPS if which == "all" else (which,)
    tasks = []
    for c in cities:
        if "main" in groups:
            tasks += [(c, "static", m, 0, {}) for m in STATIC]
            tasks += [(c, "static", m, s, {}) for m in ("tero", "harp") for s in SEEDS]
        if "transfer" in groups:
            tasks += [(c, "static", "harp", s, TUNED) for s in SEEDS]
            tasks += [(c, "dynamic", "harp", s, TUNED) for s in DYN_SEEDS]
        if "dynamic" in groups:
            tasks += [(c, "dynamic", m, 0, {}) for m in ("steiner", "steiner_hazard", "steiner_aug", "sp_union", "steiner_resolve")]
            tasks += [(c, "dynamic", m, s, {}) for m in ("tero", "harp") for s in DYN_SEEDS]
        if "ablation" in groups:
            for name, ov in ABLATION.items():
                if ov:
                    tasks += [(c, "dynamic", "harp", s, ov) for s in ABL_SEEDS]
                    if name not in ("no_boost", "cold_restart"):
                        tasks += [(c, "static", "harp", s, ov) for s in ABL_SEEDS]
        if "sensitivity" in groups and c == SENS_CITY:
            for name, vals in SENSITIVITY.items():
                for v in vals:
                    tasks += [(c, "static", "harp", s, {name: v}) for s in SENS_SEEDS]
        if "original" in groups or "main" in groups:
            tasks += [(c, "static", "original", s, {}) for s in ORIG_SEEDS]
    rank = {"main": 0, "transfer": 1, "dynamic": 2, "original": 3, "ablation": 4, "sensitivity": 5}

    def prio(t):
        c, kind, m, seed, ov = t
        if m == "original":
            g = "original"
        elif kind == "dynamic" and m == "harp" and ov and ov != TUNED:
            g = "ablation"
        elif kind == "static" and m == "harp" and ov and ov != TUNED:
            g = "sensitivity" if c == SENS_CITY and any(k in SENSITIVITY for k in ov) and ov not in ABLATION.values() else "ablation"
        elif ov == TUNED:
            g = "transfer"
        else:
            g = "dynamic" if kind == "dynamic" else "main"
        return rank[g]

    tasks.sort(key=prio)
    seen, out = set(), []
    for t in tasks:
        k = json.dumps(t, sort_keys=True)
        if k not in seen:
            seen.add(k)
            out.append(t)
    return out
