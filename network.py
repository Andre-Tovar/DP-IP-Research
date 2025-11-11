'''
Created on April 1, 2014

@author: Ted Ralphs
'''
from graph import * 
from coinor.blimpy import Stack, Queue 
import random, time

times = {}

def print_timing(func):
    def wrapper(*arg):
        t1 = time.time()
        res = func(*arg)
        t2 = time.time()
        times[func.__name__] = t2-t1
        print('%s took %0.3fms' % (func.__name__, (t2-t1)*1000.0))
        return res
    wrapper.func = func
    return wrapper

class Network(Graph):

    def __init__(self, nxGraph = None, cost = 'length', sparsify = 1.0, seed = 0, **attr):
        attr['display'] = 'off'
        Graph.__init__(self, **attr)
        random.seed(seed)
        if nxGraph != None:
            for i in nxGraph.edges:
                if random.random() < sparsify:
                    try:
                        self.add_edge(i[0], i[1], cost=nxGraph.edges[i][cost])
                    except MultipleEdgeException:
                        nxGraph.edges[i][cost] = \
                            min(nxGraph.edges[i][cost],
                                self.get_edge_attr(i[0], i[1], 'cost'))
    
    def shortest_path(self, source, destination = None, cost = 'cost', q = None):
        if q == None:
            q = PriorityQueue()
        pred = {}
        q.push(source, priority = 0)
        if source == destination:
            print("Source and destination are the same!")
            return None
        found = False
        while not q.isEmpty() and not found:
            current = q.peek()
            
            self.set_node_attr(current, 'distance', q.get_priority(current))

            for neighbor in self.get_out_neighbors(current):
                if self.get_node_attr(neighbor, 'distance') is not None:
                    continue

                edge_cost = self.get_edge_attr(current, neighbor, cost)
                new_dist = self.get_node_attr(current, 'distance') + edge_cost

                if neighbor not in q:
                    q.push(neighbor, priority=new_dist)
                    pred[neighbor] = current
                elif new_dist < q.get_priority(neighbor):
                    q.set_priority(neighbor, new_dist)
                    pred[neighbor] = current

                if neighbor == destination:
                    found = True
                    break

            q.pop()
        if found:
            path = [destination]
            current = destination
            while current != source:
                path.insert(0, pred[current])
                current = pred[current]
            return path
        if destination == None:
            return pred
        else:
            return None

    def minimum_spanning_tree(self, source, cost = 'cost', q = None):
        if q == None:
            q = PriorityQueue()
        pred = {}

        visited = set()
        q.push(source, priority=0)

        while not q.isEmpty():
            current = q.pop()
            if current in visited:
                continue
            visited.add(current)

            for neighbor in self.get_neighbors(current):
                if neighbor in visited:
                    continue
                edge_cost = self.get_edge_attr(current, neighbor, cost)
                if neighbor not in pred:
                    pred[neighbor] = current
                    q.push(neighbor, priority=edge_cost)
                else:
                    prev = pred[neighbor]
                    prev_cost = self.get_edge_attr(prev, neighbor, cost)
                    if edge_cost < prev_cost:
                        pred[neighbor] = current
                        q.push(neighbor, priority=edge_cost)

        return pred


if __name__ == '__main__':
    G = Network(splines = 'true', K = 1.5)
    G.random(numnodes = 7, density = 0.7, Euclidean = False, seedInput = 9)
    G.set_display_mode('matplotlib')
    G.display()
    print(G.shortest_path(0))
    
