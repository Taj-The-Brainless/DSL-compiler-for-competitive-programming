"""
Shortest Path Template
Handles: single-source shortest path on an explicit edge list.

Triggered when the DSL contains a 'shortest_path' goal.

The tool automatically decides the algorithm:
  - weighted=false  ->  BFS  (O(V+E), unweighted graphs)
  - weighted=true   ->  Dijkstra  (O((V+E) log V), non-negative weights)

DSL shape:
    input:
        n, m = ints()
        graph = edge_list(n, m, weighted=true/false)

    shortest_path from <src> to <dst>
"""

from .base import Template, TemplateError


class ShortestPathTemplate(Template):
    NAME = "shortest_path"

    @staticmethod
    def matches(parsed: dict) -> bool:
        return parsed.get("goal") == "shortest_path"

    def generate(self, parsed: dict) -> str:
        src         = parsed["src"]                    # e.g. "1" or "0"
        dst         = parsed["dst"]                    # e.g. "n"
        weighted    = parsed.get("weighted", False)    # bool
        input_block = parsed.get("input_block", [])

        lines = []

        for ln in input_block:
            lines.append(ln)
        if input_block:
            lines.append("")

        if weighted:
            lines += self._dijkstra(src, dst)
        else:
            lines += self._bfs(src, dst)

        return "\n".join(lines)

    # ------------------------------------------------------------------
    @staticmethod
    def _bfs(src: str, dst: str) -> list[str]:
        return [
            "from collections import deque",
            "",
            f"dist = [-1] * (n + 1)",
            f"dist[{src}] = 0",
            f"q = deque([{src}])",
            "while q:",
            "    u = q.popleft()",
            "    for v in adj[u]:",
            "        if dist[v] == -1:",
            "            dist[v] = dist[u] + 1",
            "            q.append(v)",
            "",
            f"print(dist[{dst}])",
        ]

    @staticmethod
    def _dijkstra(src: str, dst: str) -> list[str]:
        return [
            "import heapq",
            "",
            f"dist = [float('inf')] * (n + 1)",
            f"dist[{src}] = 0",
            f"heap = [(0, {src})]",
            "while heap:",
            "    d, u = heapq.heappop(heap)",
            "    if d > dist[u]:",
            "        continue",
            "    for v, w in adj[u]:",
            "        if dist[u] + w < dist[v]:",
            "            dist[v] = dist[u] + w",
            "            heapq.heappush(heap, (dist[v], v))",
            "",
            f"ans = dist[{dst}]",
            "print(ans if ans != float('inf') else -1)",
        ]