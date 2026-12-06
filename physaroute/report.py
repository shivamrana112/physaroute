import csv
import json

import numpy as np
from scipy import stats

from physaroute import config

METRICS = ["TL_km", "MD_stretch", "AD_stretch", "FT_length", "hazard_exposure",
           "resilience_index", "terminal_connectivity", "demand_served", "runtime_s", "edges"]

LABELS = {
    "original": "Original SlimeMould (lattice CA)",
    "tero": "Tero 2010 Physarum solver",
    "harp": "HARP (proposed)",
    "steiner": "Steiner tree (Mehlhorn)",
    "steiner_hazard": "Hazard-weighted Steiner",
    "steiner_aug": "Steiner + bridge augmentation",
    "sp_union": "All-pairs Dijkstra union",
    "access_spt": "Dijkstra nearest-hospital forest",
    "mst": "Terminal MST (metric closure)",
    "steiner_resolve": "Steiner re-solved each stage (oracle)",
}


def load_runs():
    runs = []
    if not config.RUNS.exists():
        return runs
    for p in sorted(config.RUNS.glob("*.json")):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
            r["file"] = p.name
            runs.append(r)
        except json.JSONDecodeError:
            continue
    return runs


def ci95(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return 0.0
    return float(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))


def agg(rows, metric):
    v = np.array([r.get(metric, np.nan) for r in rows], float)
    v = v[np.isfinite(v)]
    if not len(v):
        return {"mean": None, "std": None, "ci95": None, "n": 0}
    return {"mean": float(v.mean()), "std": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "ci95": ci95(v), "n": int(len(v)), "values": v.tolist()}


def paired_test(a_rows, b_rows, metric):
    a = {r["config"]["seed"]: r.get(metric) for r in a_rows}
    b = {r["config"]["seed"]: r.get(metric) for r in b_rows}
    seeds = sorted(set(a) & set(b))
    x = np.array([a[s] for s in seeds], float)
    y = np.array([b[s] for s in seeds], float)
    if len(seeds) < 5 or np.allclose(x, y):
        return {"n": len(seeds), "p": None}
    r = stats.wilcoxon(x, y)
    d = y - x
    return {"n": len(seeds), "statistic": float(r.statistic), "p": float(r.pvalue),
            "mean_diff": float(d.mean()), "effect_rbc": float(rank_biserial(d))}


def rank_biserial(d):
    d = d[d != 0]
    if not len(d):
        return 0.0
    ranks = stats.rankdata(np.abs(d))
    return (ranks[d > 0].sum() - ranks[d < 0].sum()) / ranks.sum()


def static_groups(runs):
    g = {}
    for r in runs:
        if r.get("kind") != "static":
            continue
        c = r["config"]
        key = (c["method"], json.dumps(c["overrides"], sort_keys=True))
        g.setdefault(key, []).append(r)
    return g


def dynamic_groups(runs):
    g = {}
    for r in runs:
        if r.get("kind") != "dynamic":
            continue
        c = r["config"]
        key = (c["method"], json.dumps(c["overrides"], sort_keys=True))
        g.setdefault(key, []).append(r)
    return g


def summarize_dynamic(rows):
    t = np.array([p["t"] for p in rows[0]["trace"]])
    served = np.array([[p["served"] for p in r["trace"]] for r in rows])
    tl = np.array([[p["TL_km"] for p in r["trace"]] for r in rows])
    rec = [x for r in rows for x in (r.get("recovery_iters") or [])]
    never = sum(1 for x in rec if x is None)
    recv = [x for x in rec if x is not None]
    auc = served.mean(axis=1)
    return {
        "t": t.tolist(), "levels": rows[0]["levels"],
        "served_mean": served.mean(axis=0).tolist(), "served_std": served.std(axis=0).tolist(),
        "TL_mean": tl.mean(axis=0).tolist(),
        "TL_during_flood": agg([{"v": a} for a in tl.mean(axis=1)], "v"),
        "served_thick_mean": np.array([[p.get("served_thick", p["served"]) for p in r["trace"]] for r in rows]).mean(axis=0).tolist(),
        "thick_auc": agg([{"v": a} for a in np.array([[p.get("served_thick", p["served"]) for p in r["trace"]] for r in rows]).mean(axis=1)], "v"),
        "service_auc": agg([{"v": a} for a in auc], "v"),
        "min_served": agg([{"v": a} for a in served.min(axis=1)], "v"),
        "recovery_mean": float(np.mean(recv)) if recv else None,
        "recovery_unrecovered": never, "recovery_events": len(rec), "n": len(rows),
        "per_seed_auc": auc.tolist(), "seeds": [r["config"]["seed"] for r in rows],
    }


def pick(groups, method, ov, seeds):
    rows = groups.get((method, json.dumps(ov, sort_keys=True)), [])
    return [r for r in rows if r["config"]["seed"] in seeds]


def build_summary(make_figures=True):
    from physaroute.experiments import SENSITIVITY, ABLATION, SEEDS, HELDOUT_SEEDS, TUNED
    runs = load_runs()
    sg = static_groups(runs)
    dg = dynamic_groups(runs)
    out = {"main": {}, "flood_curves": {}, "sensitivity": {}, "ablation_static": {},
           "dynamic": {}, "heldout": {}, "tests": {}, "labels": LABELS,
           "seeds": {"main": SEEDS, "heldout": HELDOUT_SEEDS, "tuned_overrides": TUNED}}
    main_seeds = set(SEEDS)
    for m in LABELS:
        rows = pick(sg, m, {}, main_seeds)
        if not rows:
            continue
        out["main"][m] = {k: agg(rows, k) for k in METRICS}
        curves = np.array([r["flood_service"] for r in rows])
        out["flood_curves"][m] = {"levels": rows[0]["flood_levels"], "mean": curves.mean(0).tolist(),
                                  "std": curves.std(0).tolist()}
        if m == "original":
            out["main"][m]["original_steps"] = agg([r["original"] for r in rows], "steps")
            out["main"][m]["errors"] = [r["original"]["error"] for r in rows if r["original"]["error"]]
    tero, harp = pick(sg, "tero", {}, main_seeds), pick(sg, "harp", {}, main_seeds)
    out["tests"]["harp_vs_tero"] = {k: paired_test(tero, harp, k) for k in METRICS}
    orig = pick(sg, "original", {}, main_seeds)
    out["tests"]["harp_vs_original"] = {k: paired_test(orig, harp, k) for k in METRICS}

    held = set(HELDOUT_SEEDS)
    ht, hh, hk = pick(sg, "tero", {}, held), pick(sg, "harp", {}, held), pick(sg, "harp", TUNED, held)
    for name, rows in (("tero", ht), ("harp", hh), ("harp_k8", hk)):
        if rows:
            out["heldout"][name] = {k: agg(rows, k) for k in METRICS}
            curves = np.array([r["flood_service"] for r in rows])
            out["heldout"][name]["flood_curve"] = {"levels": rows[0]["flood_levels"], "mean": curves.mean(0).tolist()}
    if hk and ht:
        out["tests"]["harp_k8_vs_tero_heldout"] = {k: paired_test(ht, hk, k) for k in METRICS}
    if hk and hh:
        out["tests"]["harp_k8_vs_harp_heldout"] = {k: paired_test(hh, hk, k) for k in METRICS}

    for name, vals in SENSITIVITY.items():
        rows_out = []
        for v in vals:
            rows = pick(sg, "harp", {name: v}, {0, 1, 2})
            if rows:
                rows_out.append({"value": v, **{k: agg(rows, k) for k in METRICS}})
        out["sensitivity"][name] = rows_out
    for name, ov in ABLATION.items():
        rows = pick(sg, "harp", ov, {0, 1, 2, 3, 4})
        if rows:
            out["ablation_static"][name] = {k: agg(rows, k) for k in METRICS}
    dyn_names = {("tero", "{}"): "tero", ("harp", json.dumps(TUNED, sort_keys=True)): "harp_k8"}
    for name, ov in ABLATION.items():
        dyn_names[("harp", json.dumps(ov, sort_keys=True))] = name
    for m in ("steiner", "steiner_hazard", "steiner_aug", "sp_union", "steiner_resolve"):
        dyn_names[(m, "{}")] = m
    for key, name in dyn_names.items():
        if key in dg:
            out["dynamic"][name] = summarize_dynamic(dg[key])
    for a_name, b_name in (("tero", "harp_full"), ("tero", "harp_k8")):
        if b_name in out["dynamic"] and a_name in out["dynamic"]:
            a, b = out["dynamic"][a_name], out["dynamic"][b_name]
            seeds = sorted(set(a["seeds"]) & set(b["seeds"]))
            x = np.array([a["per_seed_auc"][a["seeds"].index(s)] for s in seeds])
            y = np.array([b["per_seed_auc"][b["seeds"].index(s)] for s in seeds])
            out["tests"][f"dynamic_auc_{b_name}_vs_{a_name}"] = {
                "n": len(seeds), "mean_diff": float((y - x).mean()),
                "p": float(stats.wilcoxon(x, y).pvalue) if len(seeds) >= 5 and not np.allclose(x, y) else None}
    out["n_runs"] = len(runs)
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    (config.RESULTS / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    write_tables(out)
    write_markdown(out)
    if make_figures:
        figures(out)
    return out


def fmt(a, nd=3):
    if not a or a.get("mean") is None:
        return ""
    return f"{a['mean']:.{nd}f} ± {a['ci95']:.{nd}f}"


def write_tables(out):
    with open(config.RESULTS / "table_main.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method"] + METRICS)
        for m, d in out["main"].items():
            w.writerow([LABELS[m]] + [fmt(d[k]) for k in METRICS])
    with open(config.RESULTS / "table_ablation.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["variant"] + METRICS + ["dyn_service_auc", "dyn_min_served", "recovery_mean_iters"])
        names = set(out["ablation_static"]) | set(out["dynamic"])
        for n in ["harp_full", "no_hazard", "no_demand", "no_multisource", "no_boost", "cold_restart"]:
            if n not in names:
                continue
            s = out["ablation_static"].get(n, {})
            d = out["dynamic"].get(n, {})
            w.writerow([n] + [fmt(s.get(k)) for k in METRICS]
                       + [fmt(d.get("service_auc")), fmt(d.get("min_served")), d.get("recovery_mean")])
    with open(config.RESULTS / "table_sensitivity.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["parameter", "value"] + METRICS)
        for name, rows in out["sensitivity"].items():
            for r in rows:
                w.writerow([name, r["value"]] + [fmt(r[k]) for k in METRICS])


def md_table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def write_markdown(out):
    cols = [("TL_km", 1), ("AD_stretch", 3), ("MD_stretch", 3), ("FT_length", 3), ("hazard_exposure", 3),
            ("resilience_index", 3), ("terminal_connectivity", 3), ("runtime_s", 1)]
    parts = ["# Generated results tables", "",
             f"Built from {out['n_runs']} stored runs. Values are mean ± 95% t-interval over seeds.", "",
             "## Main comparison", ""]
    parts.append(md_table(["Method", "n"] + [c for c, _ in cols],
                          [[LABELS[m], d["TL_km"]["n"]] + [fmt(d[c], nd) for c, nd in cols] for m, d in out["main"].items()]))
    if out["dynamic"]:
        parts += ["", "## Dynamic rising flood", ""]
        parts.append(md_table(["Strategy", "n", "mean service", "worst service", "thick-tube service", "mean km during flood", "mean recovery iters", "unrecovered stages"],
                              [[k, d["n"], fmt(d["service_auc"]), fmt(d["min_served"]), fmt(d["thick_auc"]), fmt(d["TL_during_flood"], 1),
                                "" if d["recovery_mean"] is None else f"{d['recovery_mean']:.1f}",
                                f"{d['recovery_unrecovered']}/{d['recovery_events']}" if d["recovery_events"] else "static"]
                               for k, d in out["dynamic"].items()]))
    if out["ablation_static"]:
        parts += ["", "## Ablation (static)", ""]
        parts.append(md_table(["Variant"] + [c for c, _ in cols[:7]],
                              [[k] + [fmt(d[c], nd) for c, nd in cols[:7]] for k, d in out["ablation_static"].items()]))
    if out["sensitivity"]:
        parts += ["", "## Sensitivity (HARP, 3 seeds)", ""]
        rows = []
        for name, rs in out["sensitivity"].items():
            for r in rs:
                rows.append([name, r["value"]] + [fmt(r[c], nd) for c, nd in cols[:7]])
        parts.append(md_table(["Parameter", "Value"] + [c for c, _ in cols[:7]], rows))
    parts += ["", "## Paired Wilcoxon tests", ""]
    rows = []
    for name, tests in out["tests"].items():
        if "p" in tests:
            rows.append([name, "service_auc", tests.get("n"), fmt({"mean": tests.get("mean_diff"), "ci95": 0}, 4), "",
                         "n/a" if tests.get("p") is None else f"{tests['p']:.4g}"])
            continue
        for k, t in tests.items():
            rows.append([name, k, t.get("n"), "" if t.get("mean_diff") is None else f"{t['mean_diff']:.4f}",
                         "" if t.get("effect_rbc") is None else f"{t['effect_rbc']:.2f}",
                         "n/a" if t.get("p") is None else f"{t['p']:.4g}"])
    parts.append(md_table(["Comparison", "Metric", "n", "Mean diff (2nd − 1st)", "rank-biserial r", "p"], rows))
    (config.RESULTS / "report.md").write_text("\n".join(parts) + "\n", encoding="utf-8")


def figures(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    order = [m for m in LABELS if m in out["main"]]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
    for ax, k, t in zip(axes, ["TL_km", "AD_stretch", "FT_length", "resilience_index"],
                        ["Total length (km)", "Access stretch (lower better)", "Fault tolerance", "Flood resilience index"]):
        means = [out["main"][m][k]["mean"] for m in order]
        errs = [out["main"][m][k]["ci95"] for m in order]
        cols = ["#E0A100" if m == "harp" else "#7A8B94" if m in ("tero", "original") else "#B9C4C9" for m in order]
        ax.barh(range(len(order)), means, xerr=errs, color=cols)
        ax.set_yticks(range(len(order)))
        ax.set_yticklabels([LABELS[m] for m in order] if ax is axes[0] else [])
        ax.invert_yaxis()
        ax.set_title(t)
    fig.tight_layout()
    fig.savefig(config.FIGURES / "main_comparison.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 3.6))
    for m in order:
        c = out["flood_curves"][m]
        ax.plot(c["levels"], c["mean"], label=LABELS[m], lw=2.2 if m == "harp" else 1.2)
    ax.set_xlabel("Water level (m, SRTM datum)")
    ax.set_ylabel("Demand still reaching a hospital")
    ax.legend(fontsize=6.5, frameon=False)
    fig.tight_layout()
    fig.savefig(config.FIGURES / "flood_service_curves.png", dpi=150)
    plt.close(fig)

    if out["dynamic"]:
        fig, ax = plt.subplots(figsize=(7, 3.6))
        for n, d in out["dynamic"].items():
            ax.plot(d["t"], d["served_mean"], label=n, lw=2.2 if n == "harp_full" else 1.1)
        ax.set_xlabel("Iteration")
        ax.set_ylabel("Demand served by adapted network")
        ax.legend(fontsize=6.5, frameon=False, ncol=2)
        fig.tight_layout()
        fig.savefig(config.FIGURES / "dynamic_recovery.png", dpi=150)
        plt.close(fig)

    if out["sensitivity"]:
        fig, axes = plt.subplots(1, len(out["sensitivity"]), figsize=(13, 3.2))
        for ax, (name, rows) in zip(np.atleast_1d(axes), out["sensitivity"].items()):
            if not rows:
                continue
            xs = [r["value"] for r in rows]
            for k, c in (("resilience_index", "#2F6F9F"), ("FT_length", "#E0A100"), ("AD_stretch", "#C8423B")):
                ax.errorbar(xs, [r[k]["mean"] for r in rows], yerr=[r[k]["ci95"] for r in rows], label=k, color=c, marker="o", ms=3)
            ax.set_title(name)
        np.atleast_1d(axes)[0].legend(fontsize=7, frameon=False)
        fig.tight_layout()
        fig.savefig(config.FIGURES / "sensitivity.png", dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    build_summary()
