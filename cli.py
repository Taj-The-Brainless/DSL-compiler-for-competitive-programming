#!/usr/bin/env python3
"""
cpsolve CLI
===========

Compile a .cp DSL file to plain Python and either print it or run it.

Usage
-----
    python cli.py <file.cp>              # print generated Python to stdout
    python cli.py <file.cp> --run        # generate + execute immediately
    python cli.py <file.cp> --out out.py # write generated code to a file
    python cli.py <file.cp> --show-template  # also print which template was chosen

Examples
--------
    python cli.py solutions/max_median.cp
    python cli.py solutions/shortest_bfs.cp --run
    python cli.py solutions/interesting_drink.cp --out gen.py
"""

import argparse
import sys
import os

# allow running as  python cli.py  from the repo root
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from cpsolve.parser import parse, ParseError
from cpsolve.selector import select
from cpsolve.templates.base import TemplateError


def main():
    parser = argparse.ArgumentParser(
        prog="cpsolve",
        description="Compile a .cp DSL file to Python.",
    )
    parser.add_argument("file", help="Path to the .cp DSL file")
    parser.add_argument("--run", action="store_true",
                        help="Execute the generated code after compiling")
    parser.add_argument("--out", metavar="FILE",
                        help="Write generated Python to FILE instead of stdout")
    parser.add_argument("--show-template", action="store_true",
                        help="Print the selected template name to stderr")
    args = parser.parse_args()

    #  read source 
    try:
        with open(args.file) as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    #  parse 
    try:
        parsed = parse(source)
    except ParseError as e:
        print(f"Parse error: {e}", file=sys.stderr)
        sys.exit(1)

    #  select template 
    try:
        template = select(parsed)
    except TemplateError as e:
        print(f"Template error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.show_template:
        print(f"[cpsolve] selected template: {template.NAME}", file=sys.stderr)

    #  generate 
    code = template.generate(parsed)

    #  output 
    if args.out:
        with open(args.out, "w") as f:
            f.write(code)
        print(f"[cpsolve] written to {args.out}", file=sys.stderr)
    elif not args.run:
        print(code)

    #  run 
    if args.run:
        exec(compile(code, args.file, "exec"), {})


if __name__ == "__main__":
    main()