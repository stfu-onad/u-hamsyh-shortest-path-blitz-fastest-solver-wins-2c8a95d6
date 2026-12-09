from os import listdir
from _heapq import heappop, heappush


def main():
    pop = heappop
    push = heappush
    name = listdir('/input')[0]
    with open('/input/' + name, 'rb') as f:
        nums = list(map(int, f.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    e_end = 3 + 3 * m
    if m == 0:
        ans = ['0' if s == t else '-1'
               for s, t in zip(nums[3::2], nums[4::2])]
    else:
        ans = ['-1'] * q
        adj = [[] for _ in range(n)]
        for i in range(3, e_end, 3):
            adj[nums[i]].append((nums[i + 1], nums[i + 2]))
        # group queries: source -> {target: [answer indices]}
        # (repeated pairs share one answer slot list)
        groups = {}
        for idx, (s, t) in enumerate(zip(nums[e_end::2],
                                         nums[e_end + 1::2])):
            g = groups.get(s)
            if g is None:
                groups[s] = g = {}
            lst = g.get(t)
            if lst is None:
                g[t] = [idx]
            else:
                lst.append(idx)
        maxw = max(nums[5:e_end:3])
        tgt = bytearray(n)
        inf = float('inf')
        if maxw <= 128 and len(groups) <= 32:
            # Dial: one bucket per distinct distance, heap over bucket
            # keys. With tiny weights there are far fewer distinct
            # distances than nodes, so far fewer heap operations.
            for s, targets in groups.items():
                dist = [inf] * n
                for t in targets:
                    tgt[t] = 1
                rem = len(targets)
                dist[s] = 0
                buckets = {0: [s]}
                keys = [0]
                while keys:
                    d = pop(keys)
                    bucket = buckets.pop(d, None)
                    if bucket is None:
                        continue
                    while bucket:
                        u = bucket.pop()
                        if d != dist[u]:
                            continue
                        if tgt[u]:
                            tgt[u] = 0
                            rem -= 1
                            txt = str(d)
                            for j in targets[u]:
                                ans[j] = txt
                            if rem == 0:
                                break
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < dist[v]:
                                dist[v] = nd
                                b = buckets.get(nd)
                                if b is None:
                                    buckets[nd] = [v]
                                    push(keys, nd)
                                else:
                                    b.append(v)
                    if rem == 0:
                        break
                if rem:
                    for t in targets:
                        tgt[t] = 0
        elif len(groups) * n <= 1500000:
            # Few sources: a fresh dist list (C-speed fill) beats
            # resetting. Heap keys pack (distance, node) into one int
            # (n <= 25000 < 2**15): cheaper than tuples.
            for s, targets in groups.items():
                dist = [inf] * n
                for t in targets:
                    tgt[t] = 1
                rem = len(targets)
                dist[s] = 0
                heap = [s]
                while heap:
                    key = pop(heap)
                    u = key & 32767
                    d = key >> 15
                    if d != dist[u]:
                        continue
                    if tgt[u]:
                        tgt[u] = 0
                        rem -= 1
                        txt = str(d)
                        for j in targets[u]:
                            ans[j] = txt
                        if rem == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd << 15) | v)
                if rem:
                    for t in targets:
                        tgt[t] = 0
        else:
            # Many sources on a big graph: reuse one dist list and
            # reset only the nodes this source touched.
            dist = [inf] * n
            for s, targets in groups.items():
                for t in targets:
                    tgt[t] = 1
                rem = len(targets)
                dist[s] = 0
                touched = [s]
                heap = [s]
                while heap:
                    key = pop(heap)
                    u = key & 32767
                    d = key >> 15
                    if d != dist[u]:
                        continue
                    if tgt[u]:
                        tgt[u] = 0
                        rem -= 1
                        txt = str(d)
                        for j in targets[u]:
                            ans[j] = txt
                        if rem == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            if dist[v] == inf:
                                touched.append(v)
                            dist[v] = nd
                            push(heap, (nd << 15) | v)
                for v in touched:
                    dist[v] = inf
                if rem:
                    for t in targets:
                        tgt[t] = 0
    out = '/output/' + (name[:-3] + '.out' if name.endswith('.in')
                        else name + '.out')
    with open(out, 'wb') as f:
        f.write('\n'.join(ans).encode())


main()
