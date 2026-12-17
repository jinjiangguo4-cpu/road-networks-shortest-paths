"""Fastest multi-source Dijkstra over up to 32 directed road networks.

Reads the single input file from MAKEFUN_INPUT_DIR (fallback /input) and
writes the answer file of the same stem to MAKEFUN_OUTPUT_DIR (fallback
/output).  Each map: 'N M S', S hub indices, then M roads 'u v w'
(directed, 0 <= w <= 10^6).  Per map the answer line is the number of
nodes reachable from any hub and the sum of their shortest distances.

Speed choices: every integer is parsed in one map(int, data.split())
pass; each road is packed into one int (v << 20 | w) in a per-node
list; heap entries are packed ints too (distance << 13 | node, since
N <= 5000 < 8192); the C heap primitives are imported from _heapq so
no Python-level heapq module is compiled on the read-only sandbox.
"""

import os
from _heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    i = 1
    out = []
    for _ in range(nums[0]):
        n, m, s = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        graph = [[] for _ in range(n)]
        appends = [edges.append for edges in graph]
        it = iter(nums[i:i + 3 * m])
        i += 3 * m
        for u, v, w in zip(it, it, it):
            if u != v:  # a self-loop can never shorten a distance
                appends[u]((v << 20) | w)
        dist = [INF] * n
        heap = []
        for hub in hubs:
            dist[hub] = 0
            heappush(heap, hub)
        count = 0
        total = 0
        push, pop = heappush, heappop
        while heap:
            x = pop(heap)
            d = x >> 13
            u = x & 8191
            if d != dist[u]:
                continue
            count += 1
            total += d
            for e in graph[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
