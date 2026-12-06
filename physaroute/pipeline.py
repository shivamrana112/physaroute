import argparse
import json
import subprocess
import sys

from physaroute import config


def cmd_data(force=False):
    from physaroute.data import build, fetch
    print(json.dumps(fetch.fetch_all(force), indent=1))
    meta = build.build()["meta"]
    print(json.dumps(meta, indent=1))


def cmd_experiments(which="all", workers=4):
    from physaroute import experiments
    tasks = experiments.plan(which)
    print(f"{len(tasks)} tasks ({which}); cached runs are reused")
    experiments.run_batch(tasks, workers)
    cmd_report()


def cmd_report():
    from physaroute.report import build_summary
    s = build_summary()
    print(f"summary written: {len(s['main'])} methods, {s['n_runs']} runs -> {config.RESULTS / 'summary.json'}")


def cmd_serve(host="127.0.0.1", port=8000):
    import uvicorn
    uvicorn.run("physaroute.api:app", host=host, port=port, log_level="info")


def cmd_test():
    return subprocess.call([sys.executable, "-m", "pytest", "-q", str(config.ROOT / "tests")])


def main():
    ap = argparse.ArgumentParser(prog="physaroute")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("data")
    d.add_argument("--force", action="store_true")
    e = sub.add_parser("experiments")
    e.add_argument("which", nargs="?", default="all", choices=["main", "sensitivity", "dynamic", "heldout", "all"])
    e.add_argument("--workers", type=int, default=4)
    sub.add_parser("report")
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    sub.add_parser("test")
    a_ = sub.add_parser("all")
    a_.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.cmd == "data":
        cmd_data(a.force)
    elif a.cmd == "experiments":
        cmd_experiments(a.which, a.workers)
    elif a.cmd == "report":
        cmd_report()
    elif a.cmd == "serve":
        cmd_serve(a.host, a.port)
    elif a.cmd == "test":
        sys.exit(cmd_test())
    elif a.cmd == "all":
        cmd_data()
        cmd_experiments("all", a.workers)
        sys.exit(cmd_test())


if __name__ == "__main__":
    main()
