# Solutions to Codeforces Problems

## Overview

This document contains three `.cp` solution files that can be processed by the cpsolve tool.  
Each solution corresponds to one Codeforces problem listed below.

The solutions are written in the cpsolve DSL. To generate executable Python code, run: 

python cli.py <filename.cp> --out <output.py>


Then execute the generated Python script with the appropriate input.

---

## Problem 1: CF 507/B – Amr and Pins (Binary Search – Minimize)

**File:** `amr_pins.cp`

```
input:
    r, x1, y1, x2, y2 = map(int, input().split())

minimize steps from 0 to 200000:
    check(steps):
        return (2 * r * steps) ** 2 >= (x2 - x1) ** 2 + (y2 - y1) ** 2
```

**Input format:**  
`r x1 y1 x2 y2`

**Example run:**  
`echo "2 0 0 0 4" | python cli.py amr_pins.cp --run`


**cpsolve Output:**  
```
r, x1, y1, x2, y2 = map(int, input().split())

def check(steps):
    return (2 * r * steps) ** 2 >= (x2 - x1) ** 2 + (y2 - y1) ** 2

lo, hi = 0, 200000
while lo < hi:
    mid = (lo + hi) // 2
    if check(mid):
        hi = mid
    else:
        lo = mid + 1

print(lo)
```

---


## Problem 2: CF 460/C – Present (Binary Search – Maximize)

**File:** `present.cp`

```
input:
    n, m, w = map(int, input().split())
    flowers = list(map(int, input().split()))

maximize h from 0 to 2_000_000_000:
    check(h):
        add = [0] * (n + 1)
        extra = 0
        days = 0
        for i in range(n):
            extra += add[i]
            if flowers[i] + extra < h:
                needed = h - flowers[i] - extra
                days += needed
                extra += needed
                if i + w <= n:
                    add[i + w] -= needed
        return days <= m
```

**Input format:**  
First line: `n m w`  
Second line: `a1 a2 ... an`

**Example run:**  
`echo "6 2 3\n2 2 2 2 1 1" | python cli.py present.cp --run`



**cpsolve Output:**  
```
n, m, w = map(int, input().split())
flowers = list(map(int, input().split()))

def check(h):
    add = [0] * (n + 1)
    extra = 0
    days = 0
    for i in range(n):
        extra += add[i]
        if flowers[i] + extra < h:
            needed = h - flowers[i] - extra
            days += needed
            extra += needed
            if i + w <= n:
                add[i + w] -= needed
    return days <= m

lo, hi = 0, 2_000_000_000
while lo < hi:
    mid = (lo + hi + 1) // 2
    if check(mid):
        lo = mid
    else:
        hi = mid - 1

print(lo)
```


---

## Problem 3: CF 20C – Dijkstra? (Shortest Path – Weighted)

**File:** `dijkstra.cp`

```
input:
    n, m = map(int, input().split())
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u, v, w = map(int, input().split())
        adj[u].append((v, w))
        adj[v].append((u, w))

shortest_path from 1 to n
```

**Input format:**  
First line: `n m`  
Next `m` lines: `u v w`

**Example run:**  
`echo "5 6\n1 2 2\n2 5 5\n2 3 4\n1 4 1\n4 3 3\n3 5 1" | python cli.py dijkstra.cp --run`

**Expected output:** `1 4 3 5` (path vertices)

**cpsolve Output:**  
```
n, m = map(int, input().split())
adj = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v, w = map(int, input().split())
    adj[u].append((v, w))
    adj[v].append((u, w))

from collections import deque

dist = [-1] * (n + 1)
dist[1] = 0
q = deque([1])
while q:
    u = q.popleft()
    for v in adj[u]:
        if dist[v] == -1:
            dist[v] = dist[u] + 1
            q.append(v)

print(dist[n])
```


