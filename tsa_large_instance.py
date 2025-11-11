import random
import time
import math   
from tsa_solver import tsa_preprocess, tsa_solve, compute_min_resource, compute_min_resource_reverse
from graph import Graph
from global_constants import DIRECTED_GRAPH

def generate_random_directed_graph(num_nodes, num_edges, cost_range=(1,20), resource_range=(1,5), seed=42):
    random.seed(seed)
    G = Graph(type=DIRECTED_GRAPH)
    for i in range(num_nodes):
        G.add_node(i)
    edges_set = set()
    attempts = 0
    max_attempts = num_edges * 10 + 1000
    while len(edges_set) < num_edges and attempts < max_attempts:
        u = random.randrange(0, num_nodes)
        v = random.randrange(0, num_nodes)
        if u == v:
            attempts += 1
            continue
        if (u,v) in edges_set:
            attempts += 1
            continue
        cost = random.randint(cost_range[0], cost_range[1])
        resource = random.randint(resource_range[0], resource_range[1])
        G.add_edge(u, v, cost=cost, resource=resource)
        edges_set.add((u,v))
        attempts += 1
    if len(edges_set) < num_edges:
        print(f"Warning: only generated {len(edges_set)} edges after {attempts} attempts.")
    return G

def choose_rmax_by_percentile(G, source, dest, percentile=90):
    rf = compute_min_resource(G, source, 'resource')
    rb = compute_min_resource_reverse(G, dest, 'resource')
    values = []
    for n in G.get_node_list():
        rv = rf.get(n, float('inf'))
        bv = rb.get(n, float('inf'))
        if rv == float('inf') or bv == float('inf'):
            continue
        values.append(rv + bv)
    if not values:
        return None, rf, rb, 0
    values.sort()
    idx = min(len(values)-1, max(0, int(math.floor(len(values) * (percentile/100.0))) - 1))
    rmax = max(1, int(values[idx]))
    return rmax

def run_instance(num_nodes=100, num_edges=1000, seed=42, percent=50):
    print(f"Generating directed graph: nodes={num_nodes}, edges={num_edges}, seed={seed}")
    G = generate_random_directed_graph(num_nodes, num_edges, seed=seed)
    source = 0
    dest = num_nodes - 1
    rmax = choose_rmax_by_percentile(G, source, dest, percentile=percent)
    if rmax is None:
        print("No reachable nodes from source to destination. Aborting.")
        return
    print(f"Chosen R_max (approx {100-percent}th percentile): {rmax}")
    _, _, feasible_nodes, resource_windows = tsa_preprocess(G, source, dest, rmax, resource_attr='resource')
    n_pruned = len(G.get_node_list()) - len(feasible_nodes)
    print(f"Nodes total: {len(G.get_node_list())}, feasible after preprocessing: {len(feasible_nodes)}, pruned: {n_pruned}")

    # solve and time
    t0 = time.time()
    sol = tsa_solve(G, source, dest, rmax, resource_attr='resource', cost_attr='cost')
    t1 = time.time()
    elapsed = t1 - t0

    if not sol['feasible']:
        print("No feasible path found:", sol.get('reason'))
    else:
        print("TSA Solution Found in {:.3f} seconds".format(elapsed))
        print("Min cost (distance):", sol['min_cost'])
        print("Path length (nodes):", len(sol['path_nodes']))
        if len(sol['path_nodes']) <= 50:
            print("Path:", sol['path_nodes'])
            print("Resource levels:", sol['resource_levels'])
        else:
            print("Path (first 20 nodes shown):", sol['path_nodes'][:20])
            print("Resource levels (first 20 shown):", sol['resource_levels'][:20])

    print(f"Preprocessing pruned {n_pruned} nodes out of {len(G.get_node_list())} ({(n_pruned/len(G.get_node_list()))*100:.2f}%)")


run_instance(num_nodes=1000000, num_edges=10000000, seed=6, percent=15)
