import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
RUNS = RESULTS / "runs"
FIGURES = RESULTS / "figures"
WEB = ROOT / "web"
ORIGINAL_REPO = Path(os.environ.get("PHYSAROUTE_ORIGINAL_REPO") or next(
    (p for p in (ROOT / "original_slimemould", ROOT.parent / "original_slimemould") if p.exists()),
    ROOT / "original_slimemould",
))

BBOX = {"south": 31.885, "west": 118.665, "north": 32.145, "east": 118.995}

ROAD_CLASSES = [
    "motorway", "trunk", "primary", "secondary",
    "motorway_link", "trunk_link", "primary_link", "secondary_link",
]

DEM_GRID = (64, 64)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
]

ROAD_TILES = (3, 3)

OPENTOPODATA = "https://api.opentopodata.org/v1/srtm90m"

USER_AGENT = "physaroute-research/1.0"
