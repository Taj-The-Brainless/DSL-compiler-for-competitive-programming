"""
Sliding Window / Two-Pointer Template
Handles: find the minimum or maximum window size over an array
         satisfying some condition.

Triggered when the DSL contains a 'window' goal.

DSL shape:
    minimize/maximize window_size over <array>:
        valid(window):
            <body>
            return true/false

The tool generates an expanding/contracting two-pointer loop.
  - maximize: expand right, shrink left once condition breaks
  - minimize: expand right until valid, then shrink left while still valid
"""

from .base import Template, TemplateError


class SlidingWindowTemplate(Template):
    NAME = "sliding_window"

    @staticmethod
    def matches(parsed: dict) -> bool:
        return parsed.get("goal") in ("min_window", "max_window")

    def generate(self, parsed: dict) -> str:
        goal        = parsed["goal"]          # "min_window" | "max_window"
        array       = parsed["array"]
        valid_body  = parsed["check_body"] 
        input_block = parsed.get("input_block", [])

        lines = []

        for ln in input_block:
            lines.append(ln)
        if input_block:
            lines.append("")

        # The valid() function receives the current subarray slice
        lines.append("def valid(window):")
        for ln in valid_body:
            lines.append(f"    {ln}")
        lines.append("")

        if goal == "max_window":
            # Expand right; when valid breaks, shrink left
            lines += [
                "left = 0",
                "best = 0",
                f"for right in range(len({array})):",
                f"    while not valid({array}[left:right+1]):",
                "        left += 1",
                "    best = max(best, right - left + 1)",
                "",
                "print(best)",
            ]
        else:  # min_window
            # Expand right until valid, then shrink left as long as still valid
            lines += [
                "left = 0",
                "best = float('inf')",
                f"for right in range(len({array})):",
                f"    while valid({array}[left:right+1]) and left <= right:",
                "        best = min(best, right - left + 1)",
                "        left += 1",
                "",
                "print(best if best != float('inf') else -1)",
            ]

        return "\n".join(lines)