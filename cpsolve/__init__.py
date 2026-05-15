"""
cpsolve – DSL compiler for competitive programming problems.
"""

from .parser import parse, ParseError
from .selector import select
from .templates.base import TemplateError

def compile_source(source: str) -> str:
    """
    Parse a DSL source string and return the generated Python code.

    Example:
        code = compile_source('''
            input:
                n = int(input())
            minimize x from 0 to n:
                check(x):
                    return x * x >= n
        ''')
    """
    parsed = parse(source)
    template = select(parsed)
    return template.generate(parsed)

__all__ = [
    "parse",
    "ParseError",
    "select",
    "TemplateError",
    "compile_source",
]