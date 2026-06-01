"""
Template selector.

Given a parsed dict, automatically picks the right template.
The user never names the algorithm — the selector infers it from
the declared goal and data types.

Selection rules
───────────────
goal == "minimize" or "maximize"
    AND answer_var != "window_size"  ->  BinarySearchTemplate
goal == "min_window" or "max_window" ->  SlidingWindowTemplate
goal == "shortest_path"              ->  ShortestPathTemplate
    weighted=False (default)         ->  generates BFS
    weighted=True                    ->  generates Dijkstra
"""

from .templates import ALL_TEMPLATES
from .templates.base import TemplateError


def select(parsed: dict):
    """Return the first matching Template instance, or raise TemplateError."""
    for template in ALL_TEMPLATES:
        if template.matches(parsed):
            return template
    raise TemplateError(
        f"No template found for goal={parsed.get('goal')!r}. "
        f"Supported goals: minimize, maximize, "
        f"min_window, max_window, shortest_path."
    )