import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
WEB = ROOT / "web"
ORIGINAL_REPO = Path(os.environ.get("PHYSAROUTE_ORIGINAL_REPO") or next(
    (p for p in (ROOT / "original_slimemould", ROOT.parent / "original_slimemould") if p.exists()),
    ROOT / "original_slimemould",
))

CITIES = {
    "delhi": {
        "name": "Delhi",
        "state": "National Capital Territory of Delhi",
        "bbox": {"south": 28.50, "west": 77.05, "north": 28.76, "east": 77.34},
        "metro": "Delhi Metro",
        "water": "Yamuna river",
        "event": "On 13 July 2023 the Yamuna at Delhi's Old Railway Bridge gauge reached 208.66 m, beating the 1978 record of 207.49 m and flooding low-lying areas including Civil Lines, Kashmere Gate and Rajghat.",
        "event_level": 208.66,
    },
    "mumbai": {
        "name": "Mumbai",
        "state": "Maharashtra",
        "bbox": {"south": 18.89, "west": 72.79, "north": 19.28, "east": 73.00},
        "metro": "Mumbai Metro and Monorail",
        "water": "Arabian Sea, Mithi river and creeks",
        "event": "On 26 July 2005 the IMD gauge at Santacruz recorded 944 mm of rain in 24 hours, which, with a high tide, brought the city to a standstill.",
        "event_level": None,
    },
    "bengaluru": {
        "name": "Bengaluru",
        "state": "Karnataka",
        "bbox": {"south": 12.85, "west": 77.47, "north": 13.10, "east": 77.75},
        "metro": "Namma Metro",
        "water": "valley floors and lake chains (Vrishabhavathi, Koramangala–Challaghatta and Hebbal valleys)",
        "event": "On 4–5 September 2022 about 131 mm of overnight rain made lakes such as Bellandur overflow; the Outer Ring Road, Sarjapur Road and Varthur were under water for days.",
        "event_level": None,
    },
    "hyderabad": {
        "name": "Hyderabad",
        "state": "Telangana",
        "bbox": {"south": 17.30, "west": 78.34, "north": 17.53, "east": 78.60},
        "metro": "Hyderabad Metro Rail",
        "water": "Musi river and Hussain Sagar",
        "event": "On 13 October 2020 about 192 mm of rain fell in a day; the Musi overflowed, Hussain Sagar filled to the brim and thousands of residents were moved to relief camps.",
        "event_level": None,
    },
    "chennai": {
        "name": "Chennai",
        "state": "Tamil Nadu",
        "bbox": {"south": 12.93, "west": 80.15, "north": 13.17, "east": 80.32},
        "metro": "Chennai Metro Rail",
        "water": "Bay of Bengal, Adyar and Cooum rivers and the Buckingham Canal",
        "event": "On 1 December 2015 about 300 mm of rain, together with surplus releases from Chembarambakkam lake, sent the Adyar over its banks and left large parts of the city under water.",
        "event_level": None,
    },
}

DEFAULT_CITY = os.environ.get("PHYSAROUTE_CITY", "delhi")


def check_city(city):
    city = (city or DEFAULT_CITY).lower()
    if city not in CITIES:
        raise ValueError(f"Unknown city {city!r}. Choose one of {sorted(CITIES)}")
    return city


def raw_dir(city):
    return DATA_RAW / check_city(city)


def processed_path(city):
    return DATA_PROCESSED / f"{check_city(city)}_network.json"


def results_dir(city):
    return RESULTS / check_city(city)


def runs_dir(city):
    return results_dir(city) / "runs"


def figures_dir(city=None):
    return RESULTS / "figures" if city is None else results_dir(city) / "figures"


ROAD_CLASSES = [
    "motorway", "trunk", "primary", "secondary",
    "motorway_link", "trunk_link", "primary_link", "secondary_link",
]

METRO_ROUTES = ["subway", "light_rail", "monorail"]

DEM_GRID = (64, 64)

ROAD_TILES = (2, 2)

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

ELEVATION_API = "https://api.opentopodata.org/v1/srtm90m"

USER_AGENT = "physaroute-research/2.0"

HOSPITAL_MERGE_M = 800
STATION_MERGE_M = 250
SNAP_MAX_M = 1500
