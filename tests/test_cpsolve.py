"""
Tests for cpsolve.

Covers:
  - Parser correctness for all three template shapes
  - Selector: right template chosen for each goal keyword
  - Code generation: generated code produces correct answers when run
  - Edge cases: errors on bad DSL
"""

import sys
import os
import io
import textwrap
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from cpsolve.parser import parse, ParseError
from cpsolve.selector import select
from cpsolve.templates.base import TemplateError
from cpsolve.templates.binary_search import BinarySearchTemplate
from cpsolve.templates.sliding_window import SlidingWindowTemplate
from cpsolve.templates.shortest_path import ShortestPathTemplate
from cpsolve import compile_source


#  helpers 

def run_code(code: str, stdin: str) -> str:
    """Execute generated Python code with given stdin, return stdout."""
    old_stdin  = sys.stdin
    old_stdout = sys.stdout
    sys.stdin  = io.StringIO(stdin)
    sys.stdout = io.StringIO()
    try:
        exec(compile(code, "<generated>", "exec"), {})
        return sys.stdout.getvalue().strip()
    finally:
        sys.stdin  = old_stdin
        sys.stdout = old_stdout


# 
# 1. Parser tests
# 

class TestParser(unittest.TestCase):

    def test_binary_search_minimize(self):
        src = textwrap.dedent("""\
            input:
                r, x1, y1, x2, y2 = map(int, input().split())

            minimize steps from 0 to 200_000:
                check(steps):
                    return (2 * r * steps) ** 2 >= (x2 - x1) ** 2 + (y2 - y1) ** 2
        """)
        p = parse(src)
        self.assertEqual(p["goal"], "minimize")
        self.assertEqual(p["answer_var"], "steps")
        self.assertEqual(p["lo"], "0")
        self.assertEqual(p["hi"], "200_000")
        self.assertIn("return (2 * r * steps) ** 2 >= (x2 - x1) ** 2 + (y2 - y1) ** 2",
                      p["check_body"])

    def test_binary_search_maximize(self):
        src = textwrap.dedent("""\
            input:
                n, k = map(int, input().split())
                a = sorted(map(int, input().split()))

            maximize med from a[n//2] to 2_000_000_000:
                check(med):
                    ops = 0
                    return ops <= k
        """)
        p = parse(src)
        self.assertEqual(p["goal"], "maximize")
        self.assertEqual(p["answer_var"], "med")
        self.assertEqual(p["lo"], "a[n//2]")
        self.assertEqual(p["hi"], "2_000_000_000")

    def test_sliding_window_maximize(self):
        src = textwrap.dedent("""\
            input:
                n, k = map(int, input().split())
                a = list(map(int, input().split()))

            maximize window_size over a:
                valid(window):
                    return sum(window) <= k
        """)
        p = parse(src)
        self.assertEqual(p["goal"], "max_window")
        self.assertEqual(p["array"], "a")
        self.assertIn("return sum(window) <= k", p["check_body"])

    def test_sliding_window_minimize(self):
        src = textwrap.dedent("""\
            input:
                a = list(map(int, input().split()))

            minimize window_size over a:
                valid(window):
                    return sum(window) >= 10
        """)
        p = parse(src)
        self.assertEqual(p["goal"], "min_window")

    def test_shortest_path_unweighted(self):
        src = textwrap.dedent("""\
            input:
                n, m = map(int, input().split())
                adj = [[] for _ in range(n + 1)]
                for _ in range(m):
                    u, v = map(int, input().split())
                    adj[u].append(v)
                    adj[v].append(u)

            shortest_path from 1 to n
        """)
        p = parse(src)
        self.assertEqual(p["goal"], "shortest_path")
        self.assertEqual(p["src"], "1")
        self.assertEqual(p["dst"], "n")
        self.assertFalse(p.get("weighted", False))

    def test_shortest_path_weighted(self):
        src = textwrap.dedent("""\
            input:
                n, m = map(int, input().split())
                adj = [[] for _ in range(n + 1)]
                graph = edge_list(n, m, weighted=true)

            shortest_path from 1 to n
        """)
        p = parse(src)
        self.assertTrue(p["weighted"])

    def test_parse_error_no_goal(self):
        with self.assertRaises(ParseError):
            parse("input:\n    n = int(input())\n")

    def test_parse_error_unknown_line(self):
        with self.assertRaises(ParseError):
            parse("gibberish line here\n")


# 
# 2. Selector tests
# 

class TestSelector(unittest.TestCase):

    def test_selects_binary_search_minimize(self):
        t = select({"goal": "minimize"})
        self.assertIsInstance(t, BinarySearchTemplate)

    def test_selects_binary_search_maximize(self):
        t = select({"goal": "maximize"})
        self.assertIsInstance(t, BinarySearchTemplate)

    def test_selects_sliding_window_max(self):
        t = select({"goal": "max_window"})
        self.assertIsInstance(t, SlidingWindowTemplate)

    def test_selects_sliding_window_min(self):
        t = select({"goal": "min_window"})
        self.assertIsInstance(t, SlidingWindowTemplate)

    def test_selects_shortest_path(self):
        t = select({"goal": "shortest_path"})
        self.assertIsInstance(t, ShortestPathTemplate)

    def test_unknown_goal_raises(self):
        with self.assertRaises(TemplateError):
            select({"goal": "unknown_goal"})


# 
# 3. End-to-end correctness tests (parse -> select -> generate -> run)
# 

class TestBinarySearchGeneration(unittest.TestCase):

    def _src_amr_pins(self):
        return textwrap.dedent("""\
            input:
                r, x1, y1, x2, y2 = map(int, input().split())

            minimize steps from 0 to 200_000:
                check(steps):
                    return (2 * r * steps) ** 2 >= (x2 - x1) ** 2 + (y2 - y1) ** 2
        """)

    def test_amr_pins_same_point(self):
        # distance = 0, any r, answer should be 0
        code = compile_source(self._src_amr_pins())
        result = run_code(code, "5 3 3 3 3")
        self.assertEqual(result, "0")

    def test_amr_pins_one_step(self):
        # r=1, from (0,0) to (2,0): distance=2, step covers 2*1=2, needs 1 step
        code = compile_source(self._src_amr_pins())
        result = run_code(code, "1 0 0 2 0")
        self.assertEqual(result, "1")

    def test_amr_pins_two_steps(self):
        # r=1, from (0,0) to (3,0): distance=3, step=2, ceil(3/2)=2
        code = compile_source(self._src_amr_pins())
        result = run_code(code, "1 0 0 3 0")
        self.assertEqual(result, "2")

    def _src_max_median(self):
        return textwrap.dedent("""\
            input:
                n, k = map(int, input().split())
                a = sorted(map(int, input().split()))

            maximize med from a[n//2] to 2_000_000_000:
                check(med):
                    ops = 0
                    for i in range(n//2, n):
                        if a[i] < med:
                            ops += med - a[i]
                    return ops <= k
        """)

    def test_max_median_no_ops(self):
        # k=0, median already at a[n//2]
        code = compile_source(self._src_max_median())
        result = run_code(code, "3 0\n1 2 3")
        self.assertEqual(result, "2")

    def test_max_median_ops_available(self):
        # n=3, k=2, a=[1,2,3] sorted, median index=1 (value 2)
        # upper half is [2,3]; to reach median=3: need 1 op (2->3), 1 remaining
        # to reach median=4: need 2+1=3 ops > 2, so answer is 3
        code = compile_source(self._src_max_median())
        result = run_code(code, "3 2\n1 2 3")
        self.assertEqual(result, "3")

    def test_maximize_generates_correct_loop(self):
        code = compile_source(self._src_max_median())
        self.assertIn("lo + hi + 1", code)   # maximize uses ceiling mid
        self.assertIn("lo = mid", code)

    def test_minimize_generates_correct_loop(self):
        code = compile_source(self._src_amr_pins())
        self.assertIn("(lo + hi) // 2", code)  # minimize uses floor mid
        self.assertIn("hi = mid", code)


class TestSlidingWindowGeneration(unittest.TestCase):

    def _src_max_window(self):
        return textwrap.dedent("""\
            input:
                n, k = map(int, input().split())
                a = list(map(int, input().split()))

            maximize window_size over a:
                valid(window):
                    return sum(window) <= k
        """)

    def test_max_window_full_array(self):
        # k large enough to include whole array
        code = compile_source(self._src_max_window())
        result = run_code(code, "5 100\n1 2 3 4 5")
        self.assertEqual(result, "5")

    def test_max_window_single(self):
        # only windows of size 1 fit (k=1, all elements=2)
        code = compile_source(self._src_max_window())
        result = run_code(code, "4 1\n2 2 2 2")
        self.assertEqual(result, "0")   # no window has sum<=1

    def test_max_window_partial(self):
        code = compile_source(self._src_max_window())
        result = run_code(code, "5 6\n1 2 3 4 5")
        self.assertEqual(result, "3")   # [1,2,3] sums to 6

    def _src_min_window(self):
        return textwrap.dedent("""\
            input:
                n, k = map(int, input().split())
                a = list(map(int, input().split()))

            minimize window_size over a:
                valid(window):
                    return sum(window) >= k
        """)

    def test_min_window_basic(self):
        code = compile_source(self._src_min_window())
        result = run_code(code, "5 7\n1 2 3 4 5")
        self.assertEqual(result, "2")   # [3,4] or [4,5] sums to >=7

    def test_min_window_full(self):
        code = compile_source(self._src_min_window())
        result = run_code(code, "3 6\n1 2 3")
        self.assertEqual(result, "3")

    def test_min_window_impossible(self):
        code = compile_source(self._src_min_window())
        result = run_code(code, "3 100\n1 2 3")
        self.assertEqual(result, "-1")


class TestShortestPathGeneration(unittest.TestCase):

    def _src_bfs(self):
        return textwrap.dedent("""\
            input:
                n, m = map(int, input().split())
                adj = [[] for _ in range(n + 1)]
                for _ in range(m):
                    u, v = map(int, input().split())
                    adj[u].append(v)
                    adj[v].append(u)

            shortest_path from 1 to n
        """)

    def test_bfs_simple_path(self):
        code = compile_source(self._src_bfs())
        # 1-2-3, n=3
        result = run_code(code, "3 2\n1 2\n2 3")
        self.assertEqual(result, "2")

    def test_bfs_direct_edge(self):
        code = compile_source(self._src_bfs())
        result = run_code(code, "2 1\n1 2")
        self.assertEqual(result, "1")

    def test_bfs_no_path(self):
        code = compile_source(self._src_bfs())
        # 4 nodes, only edge 1-2; no path to 4
        result = run_code(code, "4 1\n1 2")
        self.assertEqual(result, "-1")

    def test_bfs_uses_deque(self):
        code = compile_source(self._src_bfs())
        self.assertIn("deque", code)
        self.assertNotIn("heapq", code)

    def test_dijkstra_uses_heapq(self):
        src = textwrap.dedent("""\
            input:
                n, m = map(int, input().split())
                adj = [[] for _ in range(n + 1)]
                graph = edge_list(n, m, weighted=true)
                for _ in range(m):
                    u, v, w = map(int, input().split())
                    adj[u].append((v, w))
                    adj[v].append((u, w))

            shortest_path from 1 to n
        """)
        code = compile_source(src)
        self.assertIn("heapq", code)
        self.assertNotIn("deque", code)

    def test_dijkstra_correct_answer(self):
        src = textwrap.dedent("""\
            input:
                n, m = map(int, input().split())
                adj = [[] for _ in range(n + 1)]
                graph = edge_list(n, m, weighted=true)
                for _ in range(m):
                    u, v, w = map(int, input().split())
                    adj[u].append((v, w))
                    adj[v].append((u, w))

            shortest_path from 1 to n
        """)
        code = compile_source(src)
        # 1 -1- 2 -1- 3, direct 1-3 costs 5; shortest = 2
        result = run_code(code, "3 3\n1 2 1\n2 3 1\n1 3 5")
        self.assertEqual(result, "2")


# 
# 4. Code-structure tests (generated code contains expected patterns)
# 

class TestGeneratedCodeStructure(unittest.TestCase):

    def test_binary_search_has_check_function(self):
        src = textwrap.dedent("""\
            input:
                n = int(input())
            minimize x from 0 to n:
                check(x):
                    return x * x >= n
        """)
        code = compile_source(src)
        self.assertIn("def check(x):", code)
        self.assertIn("while lo < hi:", code)

    def test_sliding_window_has_valid_function(self):
        src = textwrap.dedent("""\
            input:
                a = [1,2,3]
            maximize window_size over a:
                valid(window):
                    return True
        """)
        code = compile_source(src)
        self.assertIn("def valid(window):", code)
        self.assertIn("best", code)

    def test_shortest_path_initialises_dist(self):
        src = textwrap.dedent("""\
            input:
                n, m = map(int, input().split())
                adj = [[] for _ in range(n+1)]

            shortest_path from 1 to n
        """)
        code = compile_source(src)
        self.assertIn("dist", code)


if __name__ == "__main__":
    unittest.main(verbosity=2)