import json

import numpy as np
import pytest
from scipy.sparse.csgraph import dijkstra

from physaroute import config
from physaroute.data.build import priority_flood_onset, haversine
from physaroute.metrics import Reference, evaluate, prune, bridges_mask, terminal_distances
from physaroute.models import baselines
from physaroute.models.physarum import PhysarumSolver, tero_params, harp_params
from physaroute.network import RoadNetwork


def toy():
    nodes = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
    edges = [(0, 1, 1), (1, 2, 1), (0, 3, 1), (1, 4, 1), (2, 5, 1), (3, 4, 1), (4, 5, 1), (0, 4, 3)]
    data = {
        "meta": {"projection": {}},
        "nodes": [{"x": x * 1000.0, "y": y * 1000.0, "z": 0.0, "lat": 0, "lon": 0} for x, y in nodes],
        "edges": [{"u": u, "v": v, "length": l * 1000.0, "hazard": 1.0 if (u, v) == (1, 2) else 0.0,
                   "onset": 1.0 if (u, v) == (1, 2) else 10.0} for u, v, l in edges],
        "terminals": [
            {"node": 0, "kind": "demand", "weight": 1.0},
            {"node": 2, "kind": "demand", "weight": 2.0},
            {"node": 5, "kind": "hospital", "weight": 1.0},
            {"node": 3, "kind": "hospital", "weight": 1.0},
        ],
    }
    return RoadNetwork(data)


@pytest.fixture(scope="module")
def net():
    return toy()


def test_haversine_one_degree_latitude():
    assert abs(haversine(0, 0, 1, 0) - 111195) < 50


def test_priority_flood_onset_spill_level():
    z = np.array([[0.0, 5.0, 1.0], [9.0, 9.0, 9.0], [9.0, 9.0, 9.0]])
    on = priority_flood_onset(z, seed_quantile=0.0)
    assert on[0, 0] == 0.0
    assert on[0, 2] == 5.0
    assert on[0, 1] == 5.0


def test_terminal_distances_match_dijkstra(net):
    full = np.ones(net.m, bool)
    d = terminal_distances(net, full)
    ref = dijkstra(net.adjacency(), directed=False, indices=net.term_node)[:, net.term_node]
    assert np.allclose(d, ref)
    assert d[0, 1] == 2000.0


def test_bridges_and_fault_tolerance(net):
    tree = np.zeros(net.m, bool)
    tree[[0, 1, 2, 4]] = True
    br = bridges_mask(net, tree)
    assert br[tree].all()
    cyc = np.zeros(net.m, bool)
    cyc[[0, 1, 2, 3, 4, 5, 6]] = True
    r = evaluate(net, cyc, with_flood=False)
    assert r["FT_length"] == pytest.approx(1.0)
    r2 = evaluate(net, tree, with_flood=False)
    assert r2["FT_length"] == pytest.approx(0.0)


def test_prune_removes_dangling(net):
    m = np.zeros(net.m, bool)
    m[[0, 1, 4, 3]] = True
    p = prune(net, m)
    assert p[[0, 1, 4]].all()
    assert not p[3]


def test_stretch_is_one_on_full_graph(net):
    r = evaluate(net, np.ones(net.m, bool), Reference(net), with_flood=False)
    assert r["MD_stretch"] == pytest.approx(1.0)
    assert r["AD_stretch"] == pytest.approx(1.0)
    assert r["terminal_connectivity"] == 1.0


def test_flood_service_relative_to_reference(net):
    full = np.ones(net.m, bool)
    r = evaluate(net, full, levels=np.array([0.0, 5.0]))
    assert r["flood_service"] == [1.0, 1.0]


def test_steiner_connects_all_terminals(net):
    m = baselines.steiner(net)
    r = evaluate(net, m, with_flood=False)
    assert r["terminal_connectivity"] == 1.0
    assert r["TL_km"] <= 5.0 + 1e-9


def test_augmented_steiner_has_no_avoidable_bridges(net):
    m = prune(net, baselines.steiner_augmented(net))
    assert evaluate(net, m, with_flood=False)["FT_length"] == pytest.approx(1.0)


def test_kirchhoff_conservation(net):
    s = PhysarumSolver(net, tero_params(seed=1))
    q = s.step()
    div = net.incidence.T @ q[:, 0]
    nz = np.abs(div) > 1e-6
    assert nz.sum() == 2
    assert np.isclose(np.abs(div[nz]).sum(), 2 * s.p.I0, rtol=1e-4)


def test_physarum_two_terminal_shortest_path():
    n = toy()
    n.term_node = np.array([0, 2])
    n.term_kind = np.array(["demand", "hospital"])
    n.term_weight = np.array([1.0, 1.0])
    n.demand_idx = np.array([0])
    n.hospital_idx = np.array([1])
    s = PhysarumSolver(n, tero_params(seed=0, mu=1.8, iterations=300)).run()
    m = s.network_mask()
    assert m[0] and m[1]
    assert m.sum() == 2


def test_hazard_aversion_avoids_exposed_edge():
    n = toy()
    n.term_node = np.array([1, 2])
    n.term_kind = np.array(["demand", "hospital"])
    n.term_weight = np.array([1.0, 1.0])
    n.demand_idx = np.array([0])
    n.hospital_idx = np.array([1])
    plain = PhysarumSolver(n, tero_params(seed=0, mu=1.8, iterations=300)).run()
    averse = PhysarumSolver(n, tero_params(seed=0, mu=1.8, iterations=300, alpha_hazard=10.0)).run()
    assert plain.network_mask()[1]
    assert not averse.network_mask()[1]


def test_failure_removes_edges_and_recovers(net):
    s = PhysarumSolver(net, harp_params(seed=0, iterations=120)).run()
    failed = net.flooded(5.0)
    s.fail(failed)
    assert (s.D[failed] == 0).all()
    s.run(60)
    assert not (s.network_mask() & failed).any()
    from physaroute.experiments import served_fraction
    assert served_fraction(net, s.network_mask(), s.alive) == pytest.approx(1.0)


def test_seed_reproducibility(net):
    a = PhysarumSolver(net, harp_params(seed=3, iterations=50)).run().D
    b = PhysarumSolver(net, harp_params(seed=3, iterations=50)).run().D
    assert np.array_equal(a, b)


real = pytest.mark.skipif(not (config.DATA_PROCESSED / "nanjing_network.json").exists(), reason="processed data missing")


@real
def test_real_network_integrity():
    n = RoadNetwork.load()
    assert n.m > 500 and n.n > 300
    assert (n.length > 0).all()
    assert len(n.demand_idx) > 20 and len(n.hospital_idx) > 5
    assert np.isfinite(n.onset).all()
    assert ((n.hazard >= 0) & (n.hazard <= 1)).all()
    d = terminal_distances(n, np.ones(n.m, bool))
    assert np.isfinite(d).all()


@real
def test_original_repository_runs_unmodified():
    from physaroute.models.original import OriginalRun
    n = RoadNetwork.load()
    r = OriginalRun(n, seed=0)
    r.step(5)
    assert r.error is None
    assert r.steps == 5
    assert r.pheromone().max() > 0


def test_readout_repair_uses_only_existing_tubes(net):
    s = PhysarumSolver(net, tero_params(seed=0, iterations=1))
    s.D[:] = 1e-6
    s.D[[0, 1]] = 0.5
    s.D[[4, 6, 5]] = 5e-3
    m = s.network_mask()
    assert m[[0, 1, 4]].all()
    assert not m[[2, 3, 7]].any()
    s.D[[4, 6, 5]] = 1e-5
    m2 = s.network_mask()
    assert not m2[[4, 5, 6]].any()


@pytest.mark.skipif(not (config.RESULTS / "summary.json").exists(), reason="no results")
def test_summary_matches_stored_runs():
    from physaroute.report import load_runs
    summ = json.loads((config.RESULTS / "summary.json").read_text(encoding="utf-8"))
    runs = [r for r in load_runs() if r.get("kind") == "static" and r["config"]["method"] == "harp"
            and r["config"]["overrides"] == {} and r["config"]["seed"] in summ["seeds"]["main"]]
    assert len(runs) == summ["main"]["harp"]["TL_km"]["n"]
    assert np.isclose(np.mean([r["TL_km"] for r in runs]), summ["main"]["harp"]["TL_km"]["mean"])
    assert np.isclose(np.mean([r["resilience_index"] for r in runs]), summ["main"]["harp"]["resilience_index"]["mean"])
