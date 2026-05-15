"""
cpsolve DSL parser.

Reads a .cp file and returns a 'parsed' dict consumed by the templates.
The parser is intentionally simple: it works line-by-line, recognising
a small set of keywords rather than building a full AST.

Supported top-level constructs

1. input block
       input:
           <raw Python lines>

2. Binary-search goal
       minimize <var> from <lo> to <hi>:
           check(<var>):
               <body>

       maximize <var> from <lo> to <hi>:
           check(<var>):
               <body>

3. Sliding-window goal
       minimize window_size over <array>:
           valid(<array_param>):
               <body>

       maximize window_size over <array>:
           valid(<array_param>):
               <body>

4. Shortest-path goal
       shortest_path from <src> to <dst>
   (uses graph declared in input block as  edge_list(..., weighted=true/false))
"""

import re
from typing import Optional


class ParseError(Exception):
    pass


#  helpers 

def _strip_indent(lines: list[str], base: int) -> list[str]:
    """Remove exactly 'base' leading spaces from each line (if present)."""
    out = []
    for ln in lines:
        if ln.startswith(" " * base):
            out.append(ln[base:])
        else:
            out.append(ln.lstrip())
    return out


def _collect_indented_block(lines: list[str], start: int, min_indent: int) -> tuple[list[str], int]:
    """
    Collect lines that are indented by at least min_indent spaces,
    starting from index 'start'.  Returns (block_lines, next_index).
    """
    block = []
    i = start
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == "":        # blank lines are allowed inside blocks
            block.append("")
            i += 1
            continue
        indent = len(ln) - len(ln.lstrip())
        if indent < min_indent:
            break
        block.append(ln)
        i += 1
    # strip trailing blank lines
    while block and block[-1].strip() == "":
        block.pop()
    return block, i


#  main parser 

def parse(source: str) -> dict:
    """
    Parse DSL source text and return a dict with keys depending on the goal.

    Common keys
    -----------
    goal        : str   one of minimize / maximize / min_window /
                              max_window / shortest_path
    input_block : list[str]   raw Python lines from the input: section

    Binary-search keys
    ------------------
    answer_var  : str
    lo, hi      : str   (Python expressions)
    check_body  : list[str]

    Sliding-window keys
    -------------------
    array       : str
    check_body  : list[str]

    Shortest-path keys
    ------------------
    src, dst    : str
    weighted    : bool
    """
    lines = source.splitlines()
    parsed: dict = {}
    i = 0

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        #  blank / comment lines 
        if stripped == "" or stripped.startswith("#"):
            i += 1
            continue

        #  input: block 
        if stripped == "input:":
            block, i = _collect_indented_block(lines, i + 1, min_indent=4)
            raw = _strip_indent(block, 4)
            clean = []
            for ln in raw:
                em = re.search(r"edge_list\s*\(.*weighted\s*=\s*(true|false)", ln, re.I)
                if em:
                    parsed["weighted"] = em.group(1).lower() == "true"
                else:
                    clean.append(ln)
            parsed["input_block"] = clean
            continue

        #  minimize / maximize 
        m = re.match(
            r"(minimize|maximize)\s+(\w+)\s+from\s+(.+?)\s+to\s+(.+?)\s*:",
            stripped,
        )
        if m:
            parsed["goal"]       = m.group(1)           # minimize | maximize
            parsed["answer_var"] = m.group(2)
            parsed["lo"]         = m.group(3)
            parsed["hi"]         = m.group(4)
            # next indented block must be check(<var>):
            block, i = _collect_indented_block(lines, i + 1, min_indent=4)
            parsed["check_body"] = _parse_check_body(block)
            continue

        #  minimize / maximize window_size over <array> 
        m = re.match(
            r"(minimize|maximize)\s+window_size\s+over\s+(\w+)\s*:",
            stripped,
        )
        if m:
            direction = m.group(1)
            parsed["goal"]  = "min_window" if direction == "minimize" else "max_window"
            parsed["array"] = m.group(2)
            block, i = _collect_indented_block(lines, i + 1, min_indent=4)
            parsed["check_body"] = _parse_check_body(block)
            continue

        #  shortest_path from <src> to <dst> 
        m = re.match(r"shortest_path\s+from\s+(\S+)\s+to\s+(\S+)", stripped)
        if m:
            parsed["goal"] = "shortest_path"
            parsed["src"]  = m.group(1)
            parsed["dst"]  = m.group(2)
            i += 1
            continue

        # unrecognised line
        raise ParseError(f"Unrecognised DSL line: {raw!r}")

    if "goal" not in parsed:
        raise ParseError("No goal found (minimize/maximize/shortest_path).")

    return parsed


def _parse_check_body(block: list[str]) -> list[str]:
    """
    Given a block like:
        check(mid):
            ops = 0
            return ops <= k
    or
        valid(window):
            return sum(window) >= k

    Strip the header line and return the body lines de-indented by 8 spaces
    (4 for the outer block + 4 for the function body).
    """
    if not block:
        raise ParseError("Empty check/valid block.")
    # first line should match  check(...):  or  valid(...):
    header = block[0].strip()
    if not re.match(r"(check|valid)\s*\(.*\)\s*:", header):
        raise ParseError(f"Expected check(...): or valid(...): header, got: {header!r}")
    body_lines = block[1:]
    return _strip_indent(body_lines, 8)