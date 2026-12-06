import json
import time
import urllib.parse
import urllib.request

import numpy as np

from physaroute import config


def _post(url, payload, timeout=240):
    data = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"User-Agent": config.USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def overpass(query, attempts=24):
    wait = 5.0
    last = None
    for i in range(attempts):
        url = config.OVERPASS_ENDPOINTS[i % len(config.OVERPASS_ENDPOINTS)]
        try:
            text = _post(url, {"data": query})
            obj = json.loads(text)
            if "elements" in obj:
                return obj
            last = text[:200]
        except Exception as exc:
            last = repr(exc)
        time.sleep(wait)
        wait = min(wait * 1.6, 45)
    raise RuntimeError(f"Overpass failed: {last}")


def bbox_str(b=None):
    b = b or config.BBOX
    return f"{b['south']},{b['west']},{b['north']},{b['east']}"


def tiles():
    b = config.BBOX
    ny, nx = config.ROAD_TILES
    lats = np.linspace(b["south"], b["north"], ny + 1)
    lons = np.linspace(b["west"], b["east"], nx + 1)
    for i in range(ny):
        for j in range(nx):
            yield i * nx + j, {"south": lats[i], "west": lons[j], "north": lats[i + 1], "east": lons[j + 1]}


def fetch_roads(force=False):
    out = config.DATA_RAW / "osm_roads.json"
    if out.exists() and not force:
        return out
    classes = "|".join(config.ROAD_CLASSES)
    elements = {}
    for k, tb in tiles():
        part = config.DATA_RAW / f"osm_roads_tile{k}.json"
        if not part.exists():
            q = f'[out:json][timeout:170];way["highway"~"^({classes})$"]({bbox_str(tb)});(._;>;);out body;'
            part.write_text(json.dumps(overpass(q)), encoding="utf-8")
            print("tile", k, "ok", flush=True)
        for el in json.loads(part.read_text(encoding="utf-8"))["elements"]:
            elements[(el["type"], el["id"])] = el
    out.write_text(json.dumps({"elements": list(elements.values())}), encoding="utf-8")
    return out


def fetch_hospitals(force=False):
    out = config.DATA_RAW / "osm_hospitals.json"
    if out.exists() and not force:
        return out
    q = f'[out:json][timeout:120];nwr["amenity"="hospital"]({bbox_str()});out center tags;'
    out.write_text(json.dumps(overpass(q)), encoding="utf-8")
    return out


def fetch_dem(force=False):
    out = config.DATA_RAW / "srtm90m_grid.json"
    if out.exists() and not force:
        return out
    b = config.BBOX
    ny, nx = config.DEM_GRID
    lats = np.linspace(b["south"], b["north"], ny)
    lons = np.linspace(b["west"], b["east"], nx)
    pts = [(la, lo) for la in lats for lo in lons]
    elev = []
    for k in range(0, len(pts), 100):
        chunk = pts[k:k + 100]
        locs = "|".join(f"{la:.6f},{lo:.6f}" for la, lo in chunk)
        url = f"{config.OPENTOPODATA}?locations={urllib.parse.quote(locs, safe='|,.')}"
        for attempt in range(6):
            try:
                obj = json.loads(_get(url))
                if obj.get("status") == "OK":
                    elev.extend(r["elevation"] for r in obj["results"])
                    break
            except Exception:
                pass
            time.sleep(2 + 2 * attempt)
        else:
            raise RuntimeError("OpenTopoData request failed")
        time.sleep(1.1)
    grid = {
        "dataset": "SRTM 90m via OpenTopoData",
        "lats": lats.tolist(),
        "lons": lons.tolist(),
        "elevation": np.array(elev, dtype=float).reshape(ny, nx).tolist(),
    }
    out.write_text(json.dumps(grid), encoding="utf-8")
    return out


def fetch_all(force=False):
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    return {
        "roads": str(fetch_roads(force)),
        "hospitals": str(fetch_hospitals(force)),
        "dem": str(fetch_dem(force)),
    }


if __name__ == "__main__":
    print(fetch_all())
