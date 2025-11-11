import sys, types, heapq
module_name = 'coinor.blimpy'
if module_name not in sys.modules:
    blimpy = types.ModuleType(module_name)
    class Stack:
        def __init__(self): self._data = []
        def push(self,x): self._data.append(x)
        def pop(self): return self._data.pop()
        def isEmpty(self): return len(self._data)==0
    class Queue:
        def __init__(self): self._data = []
        def push(self,x, priority=None): self._data.append(x)
        def pop(self): return self._data.pop(0)
        def isEmpty(self): return len(self._data)==0
    class PriorityQueue:
        def __init__(self):
            self._pq = []
            self._entry_finder = {}
        def push(self, item, priority=0):
            if item in self._entry_finder:
                return
            entry = [priority, item]
            self._entry_finder[item] = entry
            heapq.heappush(self._pq, entry)
        def pop(self):
            while self._pq:
                pr_i, item = heapq.heappop(self._pq)
                if item in self._entry_finder and self._entry_finder[item][0]==pr_i:
                    del self._entry_finder[item]
                    return item
            raise KeyError('pop from empty')
        def peek(self):
            while self._pq:
                pr_i, item = self._pq[0]
                if item in self._entry_finder and self._entry_finder[item][0]==pr_i:
                    return item
                heapq.heappop(self._pq)
            raise KeyError('peek empty')
        def isEmpty(self):
            return not bool(self._entry_finder)
        def set_priority(self, item, priority):
            self.push(item, priority)
            self._entry_finder[item][0] = priority
        def get_priority(self, item):
            if item in self._entry_finder:
                return self._entry_finder[item][0]
            return None
        def __contains__(self, item):
            return item in self._entry_finder
    blimpy.Stack = Stack
    blimpy.Queue = Queue
    blimpy.PriorityQueue = PriorityQueue
    sys.modules[module_name] = blimpy
if 'coinor' not in sys.modules:
    coinor = types.ModuleType('coinor')
    sys.modules['coinor'] = coinor
    coinor.blimpy = sys.modules[module_name]
