import numpy as np
import networkx as nx
from scipy.sparse.csgraph import dijkstra

from physaroute.metrics import bridges_mask, prune


def nx_graph(net, weight=None, mask=None):
    w = net.length if weight is None else weight
    g = nx.Graph()
    idx = np.arange(net.m) if mask is None else np.where(mask)[0]
    for e in idx:
        g.add_edge(int(net.u[e]), int(net.v[e]), weight=float(w[e]), e=int(e))
    return g


def path_edges(net, pred, src, dst, eid):
    out = []
    cur = dst
    while cur != src and cur >= 0:
        prv = pred[cur]
        if prv < 0:
            return None
        out.append(eid[(min(prv, cur), max(prv, cur))])
        cur = prv
    return out


def edge_index(net):
    return {(int(min(a, b)), int(max(a, b))): i for i, (a, b) in enumerate(zip(net.u, net.v))}


def shortest_path_union(net, weight=None, pairs="all"):
    w = net.length if weight is None else weight
    eid = edge_index(net)
    adj = net.adjacency(weight=w)
    terms = net.term_node
    _, pred = dijkstra(adj, directed=False, indices=terms, return_predecessors=True)
    mask = np.zeros(net.m, bool)
    k = len(terms)
    if pairs == "all":
        todo = [(i, j) for i in range(k) for j in range(i + 1, k)]
    else:
        dist = dijkstra(adj, directed=False, indices=terms[net.hospital_idx])[:, terms]
        todo = [(int(net.hospital_idx[np.argmin(dist[:, d])]), int(d)) for d in net.demand_idx]
    for i, j in todo:
        pe = path_edges(net, pred[i], int(terms[i]), int(terms[j]), eid)
        if pe:
            mask[pe] = True
    return mask


def steiner(net, weight=None):
    w = net.length if weight is None else weight
    g = nx_graph(net, w)
    terms = sorted(set(int(t) for t in net.term_node))
    tree = nx.algorithms.approximation.steiner_tree(g, terms, weight="weight", method="mehlhorn")
    mask = np.zeros(net.m, bool)
    for a, b, d in tree.edges(data=True):
        mask[g[a][b]["e"]] = True
    return mask


def steiner_augmented(net, weight=None, max_rounds=400):
    w = net.length if weight is None else weight
    mask = prune(net, steiner(net, w))
    eid = edge_index(net)
    skip = np.zeros(net.m, bool)
    for _ in range(max_rounds):
        br = bridges_mask(net, mask) & ~skip
        if not br.any():
            break
        cand = np.where(br)[0]
        e = cand[np.argmax(net.length[cand])]
        alt = w.copy()
        alt[mask] = alt[mask] * 1e-3
        keep = np.ones(net.m, bool)
        keep[e] = False
        adj = net.adjacency(keep, weight=alt)
        _, pred = dijkstra(adj, directed=False, indices=[int(net.u[e])], return_predecessors=True)
        pe = path_edges(net, pred[0], int(net.u[e]), int(net.v[e]), eid)
        if not pe:
            skip[e] = True
            continue
        mask[pe] = True
    return mask


def mst_closure(net, weight=None):
    w = net.length if weight is None else weight
    adj = net.adjacency(weight=w)
    terms = net.term_node
    dist, pred = dijkstra(adj, directed=False, indices=terms, return_predecessors=True)
    k = len(terms)
    h = nx.Graph()
    for i in range(k):
        for j in range(i + 1, k):
            h.add_edge(i, j, weight=float(dist[i, terms[j]]))
    t = nx.minimum_spanning_tree(h)
    eid = edge_index(net)
    mask = np.zeros(net.m, bool)
    for i, j in t.edges():
        pe = path_edges(net, pred[i], int(terms[i]), int(terms[j]), eid)
        if pe:
            mask[pe] = True
    return mask, float(sum(d["weight"] for _, _, d in t.edges(data=True)))


def steiner_on_alive(net, alive):
    from scipy.sparse.csgraph import connected_components
    ncomp, lab = connected_components(net.adjacency(alive), directed=False)
    tl = lab[net.term_node]
    main = int(np.argmax(np.bincount(tl)))
    terms = sorted(set(int(t) for t in net.term_node[tl == main]))
    g = nx_graph(net, mask=alive & (lab[net.u] == main))
    tree = nx.algorithms.approximation.steiner_tree(g, terms, weight="weight", method="mehlhorn")
    mask = np.zeros(net.m, bool)
    for a, b in tree.edges():
        mask[g[a][b]["e"]] = True
    return mask
