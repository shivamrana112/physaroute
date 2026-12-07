import argparse
import json
import subprocess
import sys

from physaroute import config


def cities_arg(value):
    if not value or value == "all":
        return list(config.CITIES)
    return [config.check_city(c) for c in value.split(",")]


def cmd_data(cities, force=False):
    from physaroute.data import build, fetch
    for c in cities:
        print(json.dumps(fetch.fetch_city(c, force), indent=1))
        meta = build.build(c)["meta"]
        print(json.dumps({k: meta[k] for k in ("city", "n_nodes", "n_edges", "n_demand", "n_hospital", "total_road_km", "raw_counts")}, indent=1))


def cmd_experiments(cities, which="all", workers=2):
    from physaroute import experiments
    tasks = experiments.plan(which, cities)
    print(f"{len(tasks)} tasks ({which}) across {', '.join(cities)}; cached runs are reused")
    experiments.run_batch(tasks, workers)
    cmd_report(cities)


def cmd_report(cities=None):
    from physaroute.report import build_all
    s = build_all(cities)
    print(f"overview written: {len(s['cities'])} cities, {s['n_runs']} runs -> {config.RESULTS / 'summary.json'}")


def cmd_serve(host="127.0.0.1", port=8000):
    import uvicorn
    uvicorn.run("physaroute.api:app", host=host, port=port, log_level="info")


def cmd_test():
    return subprocess.call([sys.executable, "-m", "pytest", "-q", str(config.ROOT / "tests")])


def main():
    ap = argparse.ArgumentParser(prog="physaroute")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("data")
    d.add_argument("--cities", default="all")
    d.add_argument("--force", action="store_true")
    e = sub.add_parser("experiments")
    e.add_argument("which", nargs="?", default="all", choices=["all", "main", "transfer", "dynamic", "ablation", "sensitivity", "original"])
    e.add_argument("--cities", default="all")
    e.add_argument("--workers", type=int, default=2)
    r = sub.add_parser("report")
    r.add_argument("--cities", default="all")
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    sub.add_parser("test")
    a_ = sub.add_parser("all")
    a_.add_argument("--cities", default="all")
    a_.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    if a.cmd == "data":
        cmd_data(cities_arg(a.cities), a.force)
    elif a.cmd == "experiments":
        cmd_experiments(cities_arg(a.cities), a.which, a.workers)
    elif a.cmd == "report":
        cmd_report(cities_arg(a.cities))
    elif a.cmd == "serve":
        cmd_serve(a.host, a.port)
    elif a.cmd == "test":
        sys.exit(cmd_test())
    elif a.cmd == "all":
        cs = cities_arg(a.cities)
        cmd_data(cs)
        cmd_experiments(cs, "all", a.workers)
        sys.exit(cmd_test())


if __name__ == "__main__":
    main()
