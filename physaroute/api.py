import base64
import csv
import io
import json
import threading
import time
import uuid
from collections import OrderedDict

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from physaroute import config
from physaroute.experiments import net_ref, run_dynamic, run_method, served_fraction, STATIC
from physaroute.metrics import evaluate, prune
from physaroute.models.original import OriginalRun
from physaroute.models.physarum import PhysarumParams, PhysarumSolver, harp_params, tero_params
from physaroute.report import LABELS, build_summary, build_overview, load_runs

app = FastAPI(title="PhysaRoute API")


@app.middleware("http")
async def no_cache_static(request, call_next):
    resp = await call_next(request)
    if not request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-cache"
    return resp
SESSIONS = OrderedDict()
LOCK = threading.Lock()
JOBS = {}
MAX_SESSIONS = 16


def b64_u8(a):
    return base64.b64encode(np.ascontiguousarray(a, dtype=np.uint8).tobytes()).decode()


def encode_D(D, alive):
    lg = np.log10(np.maximum(D, 1e-6))
    q = np.clip((lg + 6) / 6 * 254, 0, 254).round().astype(np.uint8) + 1
    q[~alive] = 0
    return b64_u8(q)


def city_of(city):
    try:
        return config.check_city(city)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


CityQ = Query(None, description="City id, e.g. delhi, mumbai, bengaluru, hyderabad, chennai")


class SimCreate(BaseModel):
    city: str | None = None
    model: str = "harp"
    seed: int = 0
    params: dict = Field(default_factory=dict)


class StepReq(BaseModel):
    n: int = 5


class FloodReq(BaseModel):
    level: float


class ExperimentReq(BaseModel):
    city: str | None = None
    kind: str = "static"
    method: str = "harp"
    seeds: list[int] = Field(default_factory=lambda: [0, 1, 2])
    overrides: dict = Field(default_factory=dict)


class Session:
    def __init__(self, city, model, seed, params):
        self.city = city
        self.model = model
        self.seed = seed
        self.params = params
        self.lock = threading.Lock()
        self.level = None
        net, _ = net_ref(city)
        if model == "original":
            self.obj = OriginalRun(net, seed=seed, decay=float(params.get("decay", 0.2)))
        else:
            allowed = set(PhysarumParams.__dataclass_fields__)
            clean = {k: v for k, v in params.items() if k in allowed}
            maker = tero_params if model == "tero" else harp_params
            self.obj = PhysarumSolver(net, maker(seed=seed, **clean))

    def state(self):
        net, _ = net_ref(self.city)
        if self.model == "original":
            ph = self.obj.pheromone()
            st = self.obj.stats()
            return {"city": self.city, "model": "original", "steps": st["steps"], "reached": st["reached"], "n_foods": st["n_foods"],
                    "error": st["error"], "shape": list(ph.shape),
                    "pheromone": b64_u8(np.clip(ph / 10 * 255, 0, 255)),
                    "foods": self.obj.foods.reset_index()[["id", "x", "y"]].values.tolist(),
                    "food_edges": st["food_edges"], "agents": st["agents"][-200:],
                    "coverage": st["coverage"][-200:], "reached_series": st["reached_series"][-200:],
                    "elapsed_s": st["elapsed_s"], "done": self.obj.done()}
        s = self.obj
        mask = s.network_mask()
        return {"city": self.city, "model": self.model, "t": s.t, "D": encode_D(s.D, s.alive),
                "edges_in_network": int(mask.sum()), "TL_km": float(net.length[mask].sum() / 1000),
                "served": served_fraction(net, mask, s.alive), "level": self.level,
                "failed": int((~s.alive).sum()), "history": s.history[-300:],
                "params": s.p.to_dict()}


def get_session(sid):
    s = SESSIONS.get(sid)
    if s is None:
        raise HTTPException(404, "Simulation not found. Create a new one.")
    return s


@app.get("/api/cities")
def cities():
    out = []
    for cid, info in config.CITIES.items():
        p = config.processed_path(cid)
        meta = None
        if p.exists():
            with p.open(encoding="utf-8") as f:
                head = json.load(f)["meta"]
            meta = {k: head[k] for k in ("n_nodes", "n_edges", "n_demand", "n_hospital", "total_road_km")}
        out.append({"id": cid, "name": info["name"], "state": info["state"], "metro": info["metro"],
                    "water": info["water"], "available": meta is not None, "meta": meta,
                    "runs": len(list(config.runs_dir(cid).glob("*.json"))) if config.runs_dir(cid).exists() else 0})
    return {"default": config.DEFAULT_CITY, "cities": out}


@app.get("/api/network")
def network(city: str | None = CityQ):
    path = config.processed_path(city_of(city))
    if not path.exists():
        raise HTTPException(503, f"Processed network missing. Run: python -m physaroute.pipeline data --cities {city_of(city)}")
    return FileResponse(path, media_type="application/json")


@app.get("/api/summary")
def summary(city: str | None = CityQ):
    city = city_of(city)
    path = config.results_dir(city) / "summary.json"
    if not path.exists():
        if not config.runs_dir(city).exists():
            raise HTTPException(404, "No stored runs for this city yet")
        return JSONResponse(build_summary(city, make_figures=False))
    return FileResponse(path, media_type="application/json")


@app.get("/api/overview")
def overview():
    path = config.RESULTS / "summary.json"
    if not path.exists():
        return JSONResponse(build_overview(make_figures=False))
    return FileResponse(path, media_type="application/json")


@app.get("/api/status")
def status(city: str | None = CityQ):
    city = city_of(city)
    net, ref = net_ref(city)
    rd = config.runs_dir(city)
    return {"city": city, "nodes": net.n, "edges": net.m, "demand": int(len(net.demand_idx)),
            "hospitals": int(len(net.hospital_idx)), "sessions": len(SESSIONS),
            "runs": len(list(rd.glob("*.json"))) if rd.exists() else 0,
            "jobs": {k: {kk: vv for kk, vv in v.items() if kk != "results"} for k, v in JOBS.items()},
            "reference_MD_km": ref.md / 1000, "reference_AD_km": ref.ad / 1000,
            "meta": net.meta}


@app.post("/api/sim")
def create_sim(req: SimCreate):
    if req.model not in ("tero", "harp", "original"):
        raise HTTPException(400, "model must be tero, harp or original")
    s = Session(city_of(req.city), req.model, req.seed, req.params)
    sid = uuid.uuid4().hex[:10]
    with LOCK:
        SESSIONS[sid] = s
        while len(SESSIONS) > MAX_SESSIONS:
            SESSIONS.popitem(last=False)
    with s.lock:
        return {"id": sid, **s.state()}


@app.post("/api/sim/{sid}/step")
def step_sim(sid: str, req: StepReq):
    s = get_session(sid)
    n = max(1, min(int(req.n), 50))
    with s.lock:
        if s.model == "original":
            s.obj.step(n)
        else:
            s.obj.run(n)
        return s.state()


@app.post("/api/sim/{sid}/flood")
def flood_sim(sid: str, req: FloodReq):
    s = get_session(sid)
    if s.model == "original":
        raise HTTPException(400, "The original lattice model has no road graph to flood.")
    net, _ = net_ref(s.city)
    with s.lock:
        s.level = float(req.level)
        n = s.obj.fail(net.flooded(s.level))
        st = s.state()
        st["newly_failed"] = n
        return st


@app.get("/api/sim/{sid}/evaluate")
def eval_sim(sid: str):
    s = get_session(sid)
    net, ref = net_ref(s.city)
    with s.lock:
        mask = s.obj.road_mask() if s.model == "original" else s.obj.network_mask()
    return evaluate(net, mask, ref)


@app.delete("/api/sim/{sid}")
def delete_sim(sid: str):
    SESSIONS.pop(sid, None)
    return {"ok": True}


BASELINE_CACHE = {}


@app.get("/api/baseline/{method}")
def baseline(method: str, city: str | None = CityQ):
    city = city_of(city)
    if method not in STATIC:
        raise HTTPException(404, f"Unknown baseline. Choose one of {sorted(STATIC)}")
    if (city, method) not in BASELINE_CACHE:
        BASELINE_CACHE[(city, method)] = run_method(method, 0, {}, city)
    r = BASELINE_CACHE[(city, method)]
    return {k: v for k, v in r.items() if k != "history"}


@app.get("/api/result/{method}")
def result_mask(method: str, seed: int = 0, city: str | None = CityQ):
    city = city_of(city)
    if method not in set(STATIC) | {"tero", "harp", "original"}:
        raise HTTPException(404, "Unknown method")
    from physaroute.experiments import run_path
    cfg = {"city": city, "method": method, "seed": seed, "overrides": {}}
    if method == "original" and not run_path("static", cfg).exists():
        raise HTTPException(404, "No stored run of the original model for this city and seed")
    r = run_method(method, seed, {}, city)
    keep = ("mask", "TL_km", "AD_stretch", "MD_stretch", "FT_length", "hazard_exposure", "resilience_index",
            "terminal_connectivity", "demand_served", "flood_levels", "flood_service", "runtime_s", "edges")
    return {k: r.get(k) for k in keep}


def _job(jid, req):
    job = JOBS[jid]
    try:
        for i, seed in enumerate(req.seeds):
            if req.kind == "dynamic":
                r = run_dynamic(req.method, seed, req.overrides, req.city)
            else:
                r = run_method(req.method, seed, req.overrides, req.city)
            job["done"] = i + 1
            job["files"].append(r.get("kind", req.kind))
        build_summary(req.city, make_figures=False)
        build_overview(make_figures=False)
        job["status"] = "finished"
    except Exception as exc:
        job["status"] = "failed"
        job["error"] = f"{type(exc).__name__}: {exc}"
    job["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")


@app.post("/api/experiments")
def launch(req: ExperimentReq):
    req.city = city_of(req.city)
    valid = set(STATIC) | {"tero", "harp", "original", "steiner_resolve"}
    if req.method not in valid:
        raise HTTPException(400, f"Unknown method {req.method}")
    if req.kind not in ("static", "dynamic"):
        raise HTTPException(400, "kind must be static or dynamic")
    if not req.seeds or len(req.seeds) > 20:
        raise HTTPException(400, "Give between 1 and 20 seeds")
    allowed = set(PhysarumParams.__dataclass_fields__) | {"decay", "max_steps", "patience"}
    bad = set(req.overrides) - allowed
    if bad:
        raise HTTPException(400, f"Unknown parameters: {sorted(bad)}")
    jid = uuid.uuid4().hex[:8]
    JOBS[jid] = {"id": jid, "status": "running", "done": 0, "total": len(req.seeds), "files": [],
                 "request": req.model_dump(), "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    threading.Thread(target=_job, args=(jid, req), daemon=True).start()
    return JOBS[jid]


@app.get("/api/experiments")
def list_runs(city: str | None = CityQ):
    city = city_of(city)
    out = []
    for r in load_runs(city):
        c = r.get("config", {})
        row = {"file": r["file"], "city": city, "kind": r.get("kind"), "created": r.get("created"),
               "method": c.get("method"), "label": LABELS.get(c.get("method"), c.get("method")),
               "seed": c.get("seed"), "overrides": c.get("overrides")}
        if r.get("kind") == "static":
            for k in ("TL_km", "AD_stretch", "MD_stretch", "FT_length", "hazard_exposure", "resilience_index", "runtime_s"):
                row[k] = r.get(k)
        else:
            tr = r.get("trace", [])
            row["service_auc"] = float(np.mean([p["served"] for p in tr])) if tr else None
            row["min_served"] = float(np.min([p["served"] for p in tr])) if tr else None
        out.append(row)
    out.sort(key=lambda x: x.get("created") or "", reverse=True)
    return {"runs": out, "jobs": [j for j in JOBS.values() if j["request"].get("city") == city]}


@app.get("/api/experiments/{name}")
def get_run(name: str, city: str | None = CityQ):
    rd = config.runs_dir(city_of(city))
    path = rd / name
    if not path.exists() or path.parent != rd or not name.endswith(".json"):
        raise HTTPException(404, "Run not found")
    return FileResponse(path, media_type="application/json")


@app.get("/api/export/runs.csv")
def export_csv(city: str | None = CityQ):
    city = city_of(city)
    rows = list_runs(city)["runs"]
    keys = ["file", "city", "kind", "created", "method", "seed", "overrides", "TL_km", "AD_stretch", "MD_stretch",
            "FT_length", "hazard_exposure", "resilience_index", "runtime_s", "service_auc", "min_served"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=keys, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        r = dict(r)
        r["overrides"] = json.dumps(r.get("overrides"))
        w.writerow(r)
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=physaroute_{city}_runs.csv"})


@app.get("/api/export/summary.json")
def export_summary(city: str | None = CityQ):
    city = city_of(city)
    path = config.results_dir(city) / "summary.json"
    if not path.exists():
        raise HTTPException(404, "No summary yet")
    return FileResponse(path, media_type="application/json", filename=f"physaroute_{city}_summary.json")


@app.get("/api/export/network.geojson")
def export_geojson(source: str = "harp", sid: str | None = None, city: str | None = CityQ):
    city = city_of(city)
    if sid:
        city = get_session(sid).city
    net, ref = net_ref(city)
    if sid:
        s = get_session(sid)
        mask = s.obj.road_mask() if s.model == "original" else s.obj.network_mask()
    else:
        mask = np.zeros(net.m, bool)
        if source not in set(STATIC) | {"tero", "harp"}:
            raise HTTPException(400, "source must be a baseline, tero or harp")
        mask[run_method(source, 0, {}, city)["mask"]] = True
    mask = prune(net, mask)
    feats = []
    for e in np.where(mask)[0]:
        r = net.data["edges"][e]
        feats.append({"type": "Feature", "properties": {"edge": int(e), "length_m": r["length"], "hazard": r["hazard"],
                                                         "flood_onset_m": r["onset"], "highway": r["highway"]},
                      "geometry": {"type": "LineString", "coordinates": [[p[1], p[0]] for p in r["geom"]]}})
    body = json.dumps({"type": "FeatureCollection", "features": feats})
    return Response(body, media_type="application/geo+json",
                    headers={"Content-Disposition": f"attachment; filename=physaroute_{city}_{sid or source}.geojson"})


config.RESULTS.mkdir(parents=True, exist_ok=True)
app.mount("/results", StaticFiles(directory=config.RESULTS), name="results")
app.mount("/", StaticFiles(directory=config.WEB, html=True), name="web")
