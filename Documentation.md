# cpsolve – DSL for Competitive Programming

## Overview

cpsolve is a tool that compiles a small domain‑specific language (DSL) into Python code.  
It is designed for solving optimisation problems that can be expressed with binary search on the answer, sliding window, or shortest path.  
The tool automatically writes the efficient loop (binary search, two‑pointer, BFS/Dijkstra) – you only provide the feasibility check.

## Writing a Solution

A solution is a text file with the extension `.cp` (or any name).  
It consists of:

1. An `input:` block that contains plain Python code to read the input.
2. One **goal** (template) that describes what you want to compute.

### Input block

The line `input:` starts the block.  
All following lines that are indented by 4 spaces are treated as raw Python code (input reading).  
Example:

```
input:
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
```

You can use any Python code inside this block.  
If your problem uses an edge list for graphs, you may write an `edge_list` call – the tool will detect the `weighted=true/false` flag.

### Goal templates

#### 1. Binary search on answer

Use `minimize <var> from <lo> to <hi>:` or `maximize <var> from <lo> to <hi>:`.  
After that line, write a `check(<var>):` block (indented by 4 spaces). Inside the check block (again indented by 4 more spaces) you write the feasibility test. The block must end with a `return` statement.

Example structure:

```
minimize steps from 0 to 200000:
    check(steps):
        # your logic here
        return some_condition
```

#### 2. Sliding window (minimum or maximum window size)

Use `minimize window_size over <array_name>:` or `maximize window_size over <array_name>:`.  
Then write a `valid(window):` block. The parameter `window` is a slice of the array. Your code should return `True` if the window satisfies the required condition.

Example:

```
maximize window_size over a:
    valid(window):
        return sum(window) <= k
```

#### 3. Shortest path

Use `shortest_path from <src> to <dst>`.  
The input block must define a graph. The tool automatically detects whether the graph is weighted (by looking for `weighted=true` inside an `edge_list` call) and generates BFS or Dijkstra accordingly.

Example:

```
shortest_path from 1 to n
```

## Running the tool

The tool is a Python script `cli.py`. Run it from the terminal.

Basic usage:

```
python cli.py solution.cp
```

This prints the generated Python code to the terminal.

To save the generated code to a file:

```
python cli.py solution.cp --out output.py
```

To generate and immediately run the code:

```
python cli.py solution.cp --run
```

To see which template was selected:

```
python cli.py solution.cp --show-template
```

## Requirements

- Python 3.8 or later
- No external libraries are required for compilation; generated code may use `collections.deque` or `heapq` (standard library).

## Example

Write a file `max_median.cp`:

```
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
```

Then run:

```
python cli.py max_median.cp --out solution.py
python solution.py
```

(Supply input as required by the problem.)

## Limitations

- Only three templates are supported (binary search, sliding window, shortest path).
- The input block must be written as raw Python; no additional syntax checks are performed.
- For shortest path, the graph must be stored in an adjacency list named `adj`.
- Floating‑point binary search is not implemented (integer only).