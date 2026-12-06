import base64
import csv
import io
import json
import threading
import time
import uuid
from collections import OrderedDict

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from physaroute import config
from physaroute.experiments import net_ref, run_dynamic, run_method, served_fraction, STATIC
from physaroute.metrics import evaluate, prune
from physaroute.models.original import OriginalRun
from physaroute.models.physarum import PhysarumParams, PhysarumSolver, harp_params, tero_params
from physaroute.report import LABELS, build_summary, load_runs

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


class SimCreate(BaseModel):
    model: str = "harp"
    seed: int = 0
    params: dict = Field(default_factory=dict)


class StepReq(BaseModel):
    n: int = 5


class FloodReq(BaseModel):
    level: float


class ExperimentReq(BaseModel):
    kind: str = "static"
    method: str = "harp"
    seeds: list[int] = Field(default_factory=lambda: [0, 1, 2])
    overrides: dict = Field(default_factory=dict)


class Session:
    def __init__(self, model, seed, params):
        self.model = model
        self.seed = seed
        self.params = params
        self.lock = threading.Lock()
        self.level = None
        net, _ = net_ref()
        if model == "original":
            self.obj = OriginalRun(net, seed=seed, decay=float(params.get("decay", 0.2)))
        else:
            allowed = set(PhysarumParams.__dataclass_fields__)
            clean = {k: v for k, v in params.items() if k in allowed}
            maker = tero_params if model == "tero" else harp_params
            self.obj = PhysarumSolver(net, maker(seed=seed, **clean))

    def state(self):
        net, _ = net_ref()
        if self.model == "original":
            ph = self.obj.pheromone()
            st = self.obj.stats()
            return {"model": "original", "steps": st["steps"], "reached": st["reached"], "n_foods": st["n_foods"],
                    "error": st["error"], "shape": list(ph.shape),
                    "pheromone": b64_u8(np.clip(ph / 10 * 255, 0, 255)),
                    "foods": self.obj.foods.reset_index()[["id", "x", "y"]].values.tolist(),
                    "food_edges": st["food_edges"], "agents": st["agents"][-200:],
                    "coverage": st["coverage"][-200:], "reached_series": st["reached_series"][-200:],
                    "elapsed_s": st["elapsed_s"], "done": self.obj.done()}
        s = self.obj
        mask = s.network_mask()
        return {"model": self.model, "t": s.t, "D": encode_D(s.D, s.alive),
                "edges_in_network": int(mask.sum()), "TL_km": float(net.length[mask].sum() / 1000),
                "served": served_fraction(net, mask, s.alive), "level": self.level,
                "failed": int((~s.alive).sum()), "history": s.history[-300:],
                "params": s.p.to_dict()}


def get_session(sid):
    s = SESSIONS.get(sid)
    if s is None:
        raise HTTPException(404, "Simulation not found. Create a new one.")
    return s


@app.get("/api/network")
def network():
    path = config.DATA_PROCESSED / "nanjing_network.json"
    if not path.exists():
        raise HTTPException(503, "Processed network missing. Run: python -m physaroute.pipeline data")
    return FileResponse(path, media_type="application/json")


@app.get("/api/summary")
def summary():
    path = config.RESULTS / "summary.json"
    if not path.exists():
        return JSONResponse(build_summary(make_figures=False))
    return FileResponse(path, media_type="application/json")


@app.get("/api/status")
def status():
    net, ref = net_ref()
    return {"nodes": net.n, "edges": net.m, "demand": int(len(net.demand_idx)),
            "hospitals": int(len(net.hospital_idx)), "sessions": len(SESSIONS),
            "runs": len(list(config.RUNS.glob("*.json"))) if config.RUNS.exists() else 0,
            "jobs": {k: {kk: vv for kk, vv in v.items() if kk != "results"} for k, v in JOBS.items()},
            "reference_MD_km": ref.md / 1000, "reference_AD_km": ref.ad / 1000,
            "meta": net.meta}


@app.post("/api/sim")
def create_sim(req: SimCreate):
    if req.model not in ("tero", "harp", "original"):
        raise HTTPException(400, "model must be tero, harp or original")
    s = Session(req.model, req.seed, req.params)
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
    net, _ = net_ref()
    with s.lock:
        s.level = float(req.level)
        n = s.obj.fail(net.flooded(s.level))
        st = s.state()
        st["newly_failed"] = n
        return st


@app.get("/api/sim/{sid}/evaluate")
def eval_sim(sid: str):
    s = get_session(sid)
    net, ref = net_ref()
    with s.lock:
        mask = s.obj.road_mask() if s.model == "original" else s.obj.network_mask()
    return evaluate(net, mask, ref)


@app.delete("/api/sim/{sid}")
def delete_sim(sid: str):
    SESSIONS.pop(sid, None)
    return {"ok": True}


BASELINE_CACHE = {}


@app.get("/api/baseline/{method}")
def baseline(method: str):
    if method not in STATIC:
        raise HTTPException(404, f"Unknown baseline. Choose one of {sorted(STATIC)}")
    if method not in BASELINE_CACHE:
        BASELINE_CACHE[method] = run_method(method, 0, {})
    r = BASELINE_CACHE[method]
    return {k: v for k, v in r.items() if k != "history"}


@app.get("/api/result/{method}")
def result_mask(method: str, seed: int = 0):
    if method not in set(STATIC) | {"tero", "harp", "original"}:
        raise HTTPException(404, "Unknown method")
    r = run_method(method, seed, {})
    keep = ("mask", "TL_km", "AD_stretch", "MD_stretch", "FT_length", "hazard_exposure", "resilience_index",
            "terminal_connectivity", "demand_served", "flood_levels", "flood_service", "runtime_s", "edges")
    return {k: r.get(k) for k in keep}


def _job(jid, req):
    job = JOBS[jid]
    try:
        for i, seed in enumerate(req.seeds):
            if req.kind == "dynamic":
                r = run_dynamic(req.method, seed, req.overrides)
            else:
                r = run_method(req.method, seed, req.overrides)
            job["done"] = i + 1
            job["files"].append(r.get("kind", req.kind))
        build_summary(make_figures=False)
        job["status"] = "finished"
    except Exception as exc:
        job["status"] = "failed"
        job["error"] = f"{type(exc).__name__}: {exc}"
    job["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")


@app.post("/api/experiments")
def launch(req: ExperimentReq):
    valid = set(STATIC) | {"tero", "harp", "original", "steiner_resolve"}
    if req.method not in valid:
        raise HTTPException(400, f"Unknown method {req.method}")
    if req.kind not in ("static", "dynamic"):
        raise HTTPException(400, "kind must be static or dynamic")
    if not req.seeds or len(req.seeds) > 20:
        raise HTTPException(400, "Give between 1 and 20 seeds")
    allowed = set(PhysarumParams.__dataclass_fields__) | {"decay", "max_steps"}
    bad = set(req.overrides) - allowed
    if bad:
        raise HTTPException(400, f"Unknown parameters: {sorted(bad)}")
    jid = uuid.uuid4().hex[:8]
    JOBS[jid] = {"id": jid, "status": "running", "done": 0, "total": len(req.seeds), "files": [],
                 "request": req.model_dump(), "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    threading.Thread(target=_job, args=(jid, req), daemon=True).start()
    return JOBS[jid]


@app.get("/api/experiments")
def list_runs():
    out = []
    for r in load_runs():
        c = r.get("config", {})
        row = {"file": r["file"], "kind": r.get("kind"), "created": r.get("created"),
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
    return {"runs": out, "jobs": list(JOBS.values())}


@app.get("/api/experiments/{name}")
def get_run(name: str):
    path = config.RUNS / name
    if not path.exists() or path.parent != config.RUNS or not name.endswith(".json"):
        raise HTTPException(404, "Run not found")
    return FileResponse(path, media_type="application/json")


@app.get("/api/export/runs.csv")
def export_csv():
    rows = list_runs()["runs"]
    keys = ["file", "kind", "created", "method", "seed", "overrides", "TL_km", "AD_stretch", "MD_stretch",
            "FT_length", "hazard_exposure", "resilience_index", "runtime_s", "service_auc", "min_served"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=keys, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        r = dict(r)
        r["overrides"] = json.dumps(r.get("overrides"))
        w.writerow(r)
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=physaroute_runs.csv"})


@app.get("/api/export/summary.json")
def export_summary():
    path = config.RESULTS / "summary.json"
    if not path.exists():
        raise HTTPException(404, "No summary yet")
    return FileResponse(path, media_type="application/json", filename="physaroute_summary.json")


@app.get("/api/export/network.geojson")
def export_geojson(source: str = "harp", sid: str | None = None):
    net, ref = net_ref()
    if sid:
        s = get_session(sid)
        mask = s.obj.road_mask() if s.model == "original" else s.obj.network_mask()
    else:
        mask = np.zeros(net.m, bool)
        mask[run_method(source, 0, {})["mask"]] = True
    mask = prune(net, mask)
    feats = []
    for e in np.where(mask)[0]:
        r = net.data["edges"][e]
        feats.append({"type": "Feature", "properties": {"edge": int(e), "length_m": r["length"], "hazard": r["hazard"],
                                                         "flood_onset_m": r["onset"], "highway": r["highway"]},
                      "geometry": {"type": "LineString", "coordinates": [[p[1], p[0]] for p in r["geom"]]}})
    body = json.dumps({"type": "FeatureCollection", "features": feats})
    return Response(body, media_type="application/geo+json",
                    headers={"Content-Disposition": f"attachment; filename=physaroute_{sid or source}.geojson"})


config.FIGURES.mkdir(parents=True, exist_ok=True)
app.mount("/figures", StaticFiles(directory=config.FIGURES), name="figures")
app.mount("/", StaticFiles(directory=config.WEB, html=True), name="web")
