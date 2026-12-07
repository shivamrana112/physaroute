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
            obj = json.loads(_post(url, {"data": query}))
            if "elements" in obj:
                return obj
            last = str(obj)[:200]
        except Exception as exc:
            last = repr(exc)
        time.sleep(wait)
        wait = min(wait * 1.6, 45)
    raise RuntimeError(f"Overpass failed: {last}")


def bbox_str(b):
    return f"{b['south']},{b['west']},{b['north']},{b['east']}"


def tiles(b):
    ny, nx = config.ROAD_TILES
    lats = np.linspace(b["south"], b["north"], ny + 1)
    lons = np.linspace(b["west"], b["east"], nx + 1)
    for i in range(ny):
        for j in range(nx):
            yield i * nx + j, {"south": lats[i], "west": lons[j], "north": lats[i + 1], "east": lons[j + 1]}


def _cached(path, force, make):
    if path.exists() and not force:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(make()), encoding="utf-8")
    return path


def fetch_roads(city, force=False):
    b = config.CITIES[city]["bbox"]
    out = config.raw_dir(city) / "osm_roads.json"
    if out.exists() and not force:
        return out
    classes = "|".join(config.ROAD_CLASSES)
    elements = {}
    for k, tb in tiles(b):
        part = config.raw_dir(city) / f"osm_roads_tile{k}.json"
        if not part.exists() or force:
            q = f'[out:json][timeout:170];way["highway"~"^({classes})$"]({bbox_str(tb)});out body;>;out skel qt;'
            part.parent.mkdir(parents=True, exist_ok=True)
            part.write_text(json.dumps(overpass(q)), encoding="utf-8")
        for el in json.loads(part.read_text(encoding="utf-8"))["elements"]:
            elements[(el["type"], el["id"])] = el
    out.write_text(json.dumps({"elements": list(elements.values())}), encoding="utf-8")
    return out


def fetch_hospitals(city, force=False):
    b = config.CITIES[city]["bbox"]
    q = f'[out:json][timeout:120];nwr["amenity"="hospital"]({bbox_str(b)});out center tags;'
    return _cached(config.raw_dir(city) / "osm_hospitals.json", force, lambda: overpass(q))


def fetch_metro(city, force=False):
    b = config.CITIES[city]["bbox"]
    routes = "|".join(config.METRO_ROUTES)
    q = f'[out:json][timeout:120];(rel["route"~"^({routes})$"]({bbox_str(b)}););out geom;'
    return _cached(config.raw_dir(city) / "osm_metro_routes.json", force, lambda: overpass(q))


def fetch_stations(city, force=False):
    bs = bbox_str(config.CITIES[city]["bbox"])
    routes = "|".join(config.METRO_ROUTES)
    parts = [f'node["railway"="station"]["station"~"^({routes})$"]({bs});']
    parts += [f'node["public_transport"="station"]["{r}"="yes"]({bs});' for r in config.METRO_ROUTES]
    q = f'[out:json][timeout:120];({"".join(parts)});out body;'
    return _cached(config.raw_dir(city) / "osm_metro_stations.json", force, lambda: overpass(q))


def fetch_dem(city, force=False):
    b = config.CITIES[city]["bbox"]

    def make():
        ny, nx = config.DEM_GRID
        lats = np.linspace(b["south"], b["north"], ny)
        lons = np.linspace(b["west"], b["east"], nx)
        pts = [(la, lo) for la in lats for lo in lons]
        elev = []
        for k in range(0, len(pts), 100):
            chunk = pts[k:k + 100]
            locs = "|".join(f"{la:.6f},{lo:.6f}" for la, lo in chunk)
            url = f"{config.ELEVATION_API}?locations={urllib.parse.quote(locs, safe='|,.')}"
            for attempt in range(8):
                try:
                    obj = json.loads(_get(url))
                    if obj.get("status") == "OK":
                        elev.extend(r["elevation"] for r in obj["results"])
                        break
                except Exception:
                    pass
                time.sleep(2 + 2 * attempt)
            else:
                raise RuntimeError("Elevation request failed")
            time.sleep(1.1)
        return {"dataset": "SRTM 90 m (void-filled) via OpenTopoData", "lats": lats.tolist(),
                "lons": lons.tolist(), "elevation": np.array(elev, dtype=float).reshape(ny, nx).tolist()}

    return _cached(config.raw_dir(city) / "dem_grid.json", force, make)


def fetch_city(city, force=False):
    city = config.check_city(city)
    return {
        "roads": str(fetch_roads(city, force)),
        "hospitals": str(fetch_hospitals(city, force)),
        "metro_routes": str(fetch_metro(city, force)),
        "metro_stations": str(fetch_stations(city, force)),
        "dem": str(fetch_dem(city, force)),
    }


def fetch_all(force=False, cities=None):
    return {c: fetch_city(c, force) for c in (cities or config.CITIES)}


if __name__ == "__main__":
    print(json.dumps(fetch_all(), indent=1))
