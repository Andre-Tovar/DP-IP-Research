'''
Created on November 11th, 2025

@author: Andre Tovar
'''

import heapq
from graph import Graph
from global_constants import DIRECTED_GRAPH

def compute_min_resource(graph, source, resource_attr='resource'):
    dist = {n: float('inf') for n in graph.get_node_list()}
    dist[source] = 0
    pq = [(0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v in graph.get_out_neighbors(u):
            try:
                w = graph.get_edge_attr(u, v, resource_attr)
            except Exception:
                continue
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist

def compute_min_resource_reverse(graph, dest, resource_attr='resource'):
    dist = {n: float('inf') for n in graph.get_node_list()}
    dist[dest] = 0
    pq = [(0, dest)]
    def predecessors(node):
        if graph.graph_type == DIRECTED_GRAPH:
            return list(graph.in_neighbors.get(node, []))
        else:
            return list(graph.get_neighbors(node))
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for p in predecessors(u):
            try:
                w = graph.get_edge_attr(p, u, resource_attr)
            except Exception:
                continue
            nd = d + w
            if nd < dist[p]:
                dist[p] = nd
                heapq.heappush(pq, (nd, p))
    return dist

def tsa_preprocess(graph, source, dest, R_max, resource_attr='resource'):
    Rf = compute_min_resource(graph, source, resource_attr)
    Rb = compute_min_resource_reverse(graph, dest, resource_attr)
    feasible_nodes = set()
    resource_windows = {}
    for n in graph.get_node_list():
        rf = Rf.get(n, float('inf'))
        rb = Rb.get(n, float('inf'))
        if rf == float('inf') or rb == float('inf'):
            continue
        if rf <= R_max - rb:
            low = int(rf)
            high = int(R_max - rb)
            resource_windows[n] = (low, high)
            feasible_nodes.add(n)
    return Rf, Rb, feasible_nodes, resource_windows

def build_expanded_graph(graph, feasible_nodes, resource_windows, R_max, resource_attr='resource', cost_attr='cost'):
    Gexp = Graph(type=DIRECTED_GRAPH)
    state_map = {}
    for n in feasible_nodes:
        low, high = resource_windows[n]
        for r in range(low, high+1):
            name = f"{n}|{r}"
            Gexp.add_node(name)
            state_map[name] = (n, r)
    for u in feasible_nodes:
        for v in graph.get_out_neighbors(u):
            if v not in feasible_nodes:
                continue
            try:
                w_res = int(graph.get_edge_attr(u, v, resource_attr))
            except Exception:
                continue
            try:
                w_cost = graph.get_edge_attr(u, v, cost_attr)
            except Exception:
                w_cost = w_res
            low_u, high_u = resource_windows[u]
            low_v, high_v = resource_windows[v]
            for r_u in range(low_u, high_u+1):
                r_v = r_u + w_res
                if r_v < low_v or r_v > high_v or r_v > R_max:
                    continue
                name_u = f"{u}|{r_u}"
                name_v = f"{v}|{r_v}"
                if (name_u, name_v) not in Gexp.edge_attr:
                    Gexp.add_edge(name_u, name_v, cost=w_cost)
    return Gexp, state_map

def dijkstra_expanded(Gexp, source_state, dest_states, cost_attr='cost'):
    nodes = Gexp.get_node_list()
    dist = {n: float('inf') for n in nodes}
    prev = {}
    dist[source_state] = 0
    pq = [(0, source_state)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        if u in dest_states:
            path = []
            cur = u
            while cur in prev:
                path.append(cur)
                cur = prev[cur]
            path.append(cur)
            path.reverse()
            return d, path
        for v in Gexp.get_out_neighbors(u):
            try:
                w = Gexp.get_edge_attr(u, v, cost_attr)
            except Exception:
                continue
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return None, None

def tsa_solve(graph, source, dest, R_max, resource_attr='resource', cost_attr='cost'):
    Rf, Rb, feasible_nodes, resource_windows = tsa_preprocess(graph, source, dest, R_max, resource_attr)
    if dest not in feasible_nodes or source not in feasible_nodes:
        return {'feasible': False, 'reason': 'source or destination pruned in preprocessing', 'Rf': Rf, 'Rb': Rb}
    Gexp, state_map = build_expanded_graph(graph, feasible_nodes, resource_windows, R_max, resource_attr, cost_attr)
    src_low, src_high = resource_windows[source]
    if f"{source}|0" in Gexp.get_node_list():
        source_state = f"{source}|0"
    else:
        source_state = f"{source}|{src_low}"
    dest_states = set([name for name,(n,r) in state_map.items() if n == dest])
    min_cost, path_states = dijkstra_expanded(Gexp, source_state, dest_states, cost_attr)
    if min_cost is None:
        return {'feasible': False, 'reason': 'no feasible path in expanded graph', 'Rf': Rf, 'Rb': Rb, 'Gexp': Gexp}
    node_path = []
    resource_seq = []
    for s in path_states:
        n, r = state_map[s]
        node_path.append(n)
        resource_seq.append(r)
    compressed = []
    comp_res = []
    for idx,(n,r) in enumerate(zip(node_path, resource_seq)):
        if idx==0 or n != node_path[idx-1]:
            compressed.append(n)
            comp_res.append(r)
    return {
        'feasible': True,
        'min_cost': min_cost,
        'path_nodes': compressed,
        'resource_levels': comp_res,
        'Rf': Rf,
        'Rb': Rb,
        'resource_windows': resource_windows
    }
