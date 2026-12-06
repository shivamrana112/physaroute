import heapq
import json
import math

import numpy as np
from scipy.spatial import cKDTree

from physaroute import config

EARTH_R = 6371008.8


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_R * math.asin(math.sqrt(a))


class Projector:
    def __init__(self, lat0, lon0):
        self.lat0, self.lon0 = lat0, lon0
        self.kx = math.cos(math.radians(lat0)) * math.pi * EARTH_R / 180
        self.ky = math.pi * EARTH_R / 180

    def __call__(self, lat, lon):
        return (np.asarray(lon) - self.lon0) * self.kx, (np.asarray(lat) - self.lat0) * self.ky


class DEM:
    def __init__(self, grid):
        self.lats = np.asarray(grid["lats"], float)
        self.lons = np.asarray(grid["lons"], float)
        z = np.asarray(grid["elevation"], float)
        if np.isnan(z).any():
            z = np.where(np.isnan(z), np.nanmedian(z), z)
        self.z = z
        self.onset = priority_flood_onset(z)

    def _frac(self, lat, lon):
        fy = (np.asarray(lat) - self.lats[0]) / (self.lats[-1] - self.lats[0]) * (len(self.lats) - 1)
        fx = (np.asarray(lon) - self.lons[0]) / (self.lons[-1] - self.lons[0]) * (len(self.lons) - 1)
        return np.clip(fy, 0, len(self.lats) - 1), np.clip(fx, 0, len(self.lons) - 1)

    def bilinear(self, field, lat, lon):
        fy, fx = self._frac(lat, lon)
        y0 = np.minimum(np.floor(fy).astype(int), len(self.lats) - 2)
        x0 = np.minimum(np.floor(fx).astype(int), len(self.lons) - 2)
        ty, tx = fy - y0, fx - x0
        f = field
        return ((1 - ty) * (1 - tx) * f[y0, x0] + (1 - ty) * tx * f[y0, x0 + 1]
                + ty * (1 - tx) * f[y0 + 1, x0] + ty * tx * f[y0 + 1, x0 + 1])

    def elevation(self, lat, lon):
        return self.bilinear(self.z, lat, lon)

    def flood_onset(self, lat, lon):
        return np.maximum(self.bilinear(self.onset, lat, lon), self.elevation(lat, lon))


def priority_flood_onset(z, seed_quantile=0.02):
    ny, nx = z.shape
    onset = np.full(z.shape, np.inf)
    thr = np.quantile(z, seed_quantile)
    heap = []
    for i in range(ny):
        for j in range(nx):
            if z[i, j] <= thr:
                onset[i, j] = z[i, j]
                heapq.heappush(heap, (z[i, j], i, j))
    while heap:
        lvl, i, j = heapq.heappop(heap)
        if lvl > onset[i, j]:
            continue
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < ny and 0 <= b < nx:
                cand = max(lvl, z[a, b])
                if cand < onset[a, b]:
                    onset[a, b] = cand
                    heapq.heappush(heap, (cand, a, b))
    return onset


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build_road_graph(osm):
    nodes = {}
    ways = []
    for el in osm["elements"]:
        if el["type"] == "node":
            nodes[el["id"]] = (el["lat"], el["lon"])
        elif el["type"] == "way":
            ways.append(el)
    usage = {}
    for w in ways:
        for k, nid in enumerate(w["nodes"]):
            usage[nid] = usage.get(nid, 0) + (2 if k in (0, len(w["nodes"]) - 1) else 1)
    edges = {}
    for w in ways:
        hw = w.get("tags", {}).get("highway", "")
        seq = [n for n in w["nodes"] if n in nodes]
        if len(seq) < 2:
            continue
        start = 0
        for k in range(1, len(seq)):
            if k == len(seq) - 1 or usage.get(seq[k], 0) > 1:
                seg = seq[start:k + 1]
                a, b = seg[0], seg[-1]
                if a != b:
                    length = sum(haversine(*nodes[p], *nodes[q]) for p, q in zip(seg, seg[1:]))
                    key = (min(a, b), max(a, b))
                    geom = [nodes[p] for p in seg]
                    if a > b:
                        geom = geom[::-1]
                    if key not in edges or edges[key]["length"] > length:
                        edges[key] = {"length": length, "highway": hw, "geom": geom}
                start = k
    return nodes, edges


def largest_component(node_ids, edge_keys):
    parent = {n: n for n in node_ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edge_keys:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    groups = {}
    for n in node_ids:
        groups.setdefault(find(n), []).append(n)
    return set(max(groups.values(), key=len))


def simplify_geom(geom, max_pts=24):
    if len(geom) <= max_pts:
        return geom
    idx = np.linspace(0, len(geom) - 1, max_pts).round().astype(int)
    return [geom[i] for i in idx]


def metro_lines():
    path = config.ORIGINAL_REPO / "nanjing_edges.geojson"
    feats = load_json(path)["features"]
    lines = []
    for f in feats:
        props = f["properties"]
        coords = [(c[1], c[0]) for c in f["geometry"]["coordinates"]]
        lines.append({"ref": props.get("ref"), "color": props.get("stroke"), "coords": coords})
    return lines


def metro_stations(lines):
    feats = load_json(config.ORIGINAL_REPO / "nanjing_nodes.geojson")["features"]
    b = config.BBOX
    pts = []
    for f in feats:
        color = f["properties"].get("marker-color")
        if not color:
            continue
        lon, lat = f["geometry"]["coordinates"]
        if b["south"] <= lat <= b["north"] and b["west"] <= lon <= b["east"]:
            pts.append((lat, lon, color))
    proj = Projector((b["south"] + b["north"]) / 2, (b["west"] + b["east"]) / 2)
    line_pts = []
    for li in lines:
        c = np.array(li["coords"])
        x, y = proj(c[:, 0], c[:, 1])
        line_pts.append(np.c_[x, y])
    stations = []
    for lat, lon, color in pts:
        sx, sy = proj(lat, lon)
        refs = set()
        for li, lp in zip(lines, line_pts):
            if np.min(np.hypot(lp[:, 0] - sx, lp[:, 1] - sy)) < 120:
                refs.add(li["ref"])
        stations.append({"lat": lat, "lon": lon, "marker": color, "lines": sorted(r for r in refs if r)})
    return stations


def hospitals_from_osm(osm):
    out = []
    for el in osm["elements"]:
        tags = el.get("tags", {})
        if "lat" in el:
            lat, lon = el["lat"], el["lon"]
        elif "center" in el:
            lat, lon = el["center"]["lat"], el["center"]["lon"]
        else:
            continue
        name = tags.get("name:en") or tags.get("name")
        if not name:
            continue
        beds = tags.get("beds")
        try:
            beds = int(beds)
        except (TypeError, ValueError):
            beds = None
        out.append({"lat": lat, "lon": lon, "name": name, "name_zh": tags.get("name"),
                    "osm_type": el["type"], "osm_id": el["id"], "beds": beds,
                    "emergency": tags.get("emergency")})
    return out


def dedupe(points, proj, radius, prefer=None):
    if prefer:
        points = sorted(points, key=prefer)
    kept = []
    xy = []
    for p in points:
        x, y = proj(p["lat"], p["lon"])
        if all(math.hypot(x - a, y - b) > radius for a, b in xy):
            kept.append(p)
            xy.append((x, y))
    return kept


def build(write=True):
    roads = load_json(config.DATA_RAW / "osm_roads.json")
    hosp_osm = load_json(config.DATA_RAW / "osm_hospitals.json")
    dem = DEM(load_json(config.DATA_RAW / "srtm90m_grid.json"))
    b = config.BBOX
    lat0, lon0 = (b["south"] + b["north"]) / 2, (b["west"] + b["east"]) / 2
    proj = Projector(lat0, lon0)

    nodes, edges = build_road_graph(roads)
    raw_counts = {"osm_nodes": len(nodes), "segments": len(edges)}
    used = {n for e in edges for n in e}
    keep = largest_component(used, edges.keys())
    edges = {k: v for k, v in edges.items() if k[0] in keep and k[1] in keep}

    lines = metro_lines()
    stations = dedupe(metro_stations(lines), proj, 250, prefer=lambda s: -len(s["lines"]))
    hospitals = hospitals_from_osm(hosp_osm)
    hospitals = [h for h in hospitals if b["south"] <= h["lat"] <= b["north"] and b["west"] <= h["lon"] <= b["east"]]
    hospitals = dedupe(hospitals, proj, 600,
                       prefer=lambda h: (h["osm_type"] == "node", -(h["beds"] or 0), h["name"]))

    node_list = sorted(keep)
    coords = np.array([nodes[n] for n in node_list])
    tree = cKDTree(np.c_[proj(coords[:, 0], coords[:, 1])])

    protected = set()
    terminals = []
    for kind, items in (("demand", stations), ("hospital", hospitals)):
        for it in items:
            x, y = proj(it["lat"], it["lon"])
            dist, k = tree.query([x, y])
            if dist > 1500:
                continue
            terminals.append({**it, "kind": kind, "osm_node": node_list[k], "snap_m": float(dist)})
            protected.add(node_list[k])

    work = dict(edges)
    adj = {}
    for (a, c) in work:
        adj.setdefault(a, set()).add(c)
        adj.setdefault(c, set()).add(a)
    changed = True
    while changed:
        changed = False
        for n in list(adj):
            if n in protected:
                continue
            nb = adj.get(n)
            if nb is None or len(nb) != 2:
                continue
            a, c = tuple(nb)
            if c in adj[a]:
                continue
            e1 = work.pop((min(a, n), max(a, n)))
            e2 = work.pop((min(c, n), max(c, n)))
            g1 = e1["geom"] if a < n else e1["geom"][::-1]
            g2 = e2["geom"] if n < c else e2["geom"][::-1]
            geom = g1 + g2[1:]
            if a > c:
                geom = geom[::-1]
            hw = e1["highway"] if e1["length"] >= e2["length"] else e2["highway"]
            work[(min(a, c), max(a, c))] = {"length": e1["length"] + e2["length"], "highway": hw, "geom": geom}
            adj[a].discard(n)
            adj[c].discard(n)
            adj[a].add(c)
            adj[c].add(a)
            del adj[n]
            changed = True
    contracted = work

    final_nodes = sorted({n for e in contracted for n in e})
    index = {n: i for i, n in enumerate(final_nodes)}
    nlat = np.array([nodes[n][0] for n in final_nodes])
    nlon = np.array([nodes[n][1] for n in final_nodes])
    nx_, ny_ = proj(nlat, nlon)
    nz = dem.elevation(nlat, nlon)

    edge_rows = []
    for (a, c), e in sorted(contracted.items()):
        g = np.array(e["geom"])
        onset = float(np.min(dem.flood_onset(g[:, 0], g[:, 1])))
        zmin = float(np.min(dem.elevation(g[:, 0], g[:, 1])))
        edge_rows.append({"u": index[a], "v": index[c], "length": round(e["length"], 2),
                          "highway": e["highway"], "onset": round(onset, 3), "zmin": round(zmin, 3),
                          "geom": [[round(p[0], 6), round(p[1], 6)] for p in simplify_geom(e["geom"])]})
    onsets = np.array([r["onset"] for r in edge_rows])
    w_lo, w_hi = np.quantile(onsets, 0.05), np.quantile(onsets, 0.5)
    for r in edge_rows:
        r["hazard"] = round(float(np.clip((w_hi - r["onset"]) / (w_hi - w_lo), 0, 1)), 4)

    term_rows = []
    seen = {}
    for t in terminals:
        ni = index[t["osm_node"]]
        if ni in seen:
            prev = term_rows[seen[ni]]
            if prev["kind"] == t["kind"] and t["kind"] == "demand":
                prev["weight"] += max(1, len(t.get("lines", [])))
            continue
        weight = max(1, len(t.get("lines", []))) if t["kind"] == "demand" else float(t.get("beds") or 1)
        row = {"id": len(term_rows), "node": ni, "kind": t["kind"], "lat": t["lat"], "lon": t["lon"],
               "weight": weight, "snap_m": round(t["snap_m"], 1)}
        if t["kind"] == "hospital":
            row.update({"name": t["name"], "name_zh": t.get("name_zh"), "osm": f"{t['osm_type']}/{t['osm_id']}",
                        "beds": t.get("beds"), "emergency": t.get("emergency")})
        else:
            row.update({"lines": t.get("lines", []), "marker": t.get("marker")})
        seen[ni] = len(term_rows)
        term_rows.append(row)
    hosp_rows = [t for t in term_rows if t["kind"] == "hospital"]
    if any(t["beds"] for t in hosp_rows):
        med = float(np.median([t["beds"] for t in hosp_rows if t["beds"]]))
        for t in hosp_rows:
            t["weight"] = float(t["beds"]) / med if t["beds"] else 1.0
    else:
        for t in hosp_rows:
            t["weight"] = 1.0

    out = {
        "meta": {
            "city": "Nanjing, China",
            "bbox": config.BBOX,
            "projection": {"lat0": lat0, "lon0": lon0, "kx": proj.kx, "ky": proj.ky},
            "sources": {
                "roads": "OpenStreetMap via Overpass API (ODbL)",
                "hospitals": "OpenStreetMap amenity=hospital via Overpass API (ODbL)",
                "metro": "MoeBuTa/SlimeMould nanjing_nodes/edges.geojson (OpenStreetMap-derived)",
                "elevation": "SRTM 90 m via OpenTopoData",
            },
            "raw_counts": raw_counts,
            "hazard_quantiles": {"w_lo": float(w_lo), "w_hi": float(w_hi)},
            "n_nodes": len(final_nodes), "n_edges": len(edge_rows),
            "n_demand": sum(t["kind"] == "demand" for t in term_rows),
            "n_hospital": len(hosp_rows),
            "total_road_km": round(sum(r["length"] for r in edge_rows) / 1000, 2),
        },
        "nodes": [{"x": round(float(a), 2), "y": round(float(c), 2), "lat": round(float(la), 6),
                   "lon": round(float(lo), 6), "z": round(float(z), 2)}
                  for a, c, la, lo, z in zip(nx_, ny_, nlat, nlon, nz)],
        "edges": edge_rows,
        "terminals": term_rows,
        "metro": lines,
        "dem": {"lats": dem.lats.tolist(), "lons": dem.lons.tolist(),
                "z": np.round(dem.z, 1).tolist(), "onset": np.round(dem.onset, 2).tolist()},
    }
    if write:
        config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
        (config.DATA_PROCESSED / "nanjing_network.json").write_text(json.dumps(out), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = build()
    print(json.dumps(o["meta"], indent=2))
