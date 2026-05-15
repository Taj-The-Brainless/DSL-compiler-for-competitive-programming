"""
Binary Search on Answer Template
Handles: minimize/maximize problems with a monotonic feasibility check.

Triggered when the DSL contains a 'minimize' or 'maximize' goal.
"""

from .base import Template, TemplateError


class BinarySearchTemplate(Template):
    NAME = "binary_search"

    @staticmethod
    def matches(parsed: dict) -> bool:
        return parsed.get("goal") in ("minimize", "maximize")

    def generate(self, parsed: dict) -> str:
        goal        = parsed["goal"]           # "minimize" | "maximize"
        var         = parsed["answer_var"]     # e.g. "mid"
        lo          = parsed["lo"]             # e.g. "0"
        hi          = parsed["hi"]             # e.g. "10**9"
        check_body  = parsed["check_body"]     # list of code lines
        input_block = parsed.get("input_block", [])

        lines = []

        for ln in input_block:
            lines.append(ln)
        if input_block:
            lines.append("")

        lines.append(f"def check({var}):")
        for ln in check_body:
            lines.append(f"    {ln}")
        lines.append("")

        lines.append(f"lo, hi = {lo}, {hi}")
        lines.append("while lo < hi:")
        if goal == "minimize":
            lines.append("    mid = (lo + hi) // 2")
            lines.append("    if check(mid):")
            lines.append("        hi = mid")
            lines.append("    else:")
            lines.append("        lo = mid + 1")
        else:  # maximize
            lines.append("    mid = (lo + hi + 1) // 2")
            lines.append("    if check(mid):")
            lines.append("        lo = mid")
            lines.append("    else:")
            lines.append("        hi = mid - 1")

        lines.append("")
        lines.append("print(lo)")

        return "\n".join(lines)