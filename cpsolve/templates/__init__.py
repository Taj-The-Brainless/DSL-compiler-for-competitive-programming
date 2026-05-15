"""
Templates package – automatic algorithm selection.
"""

from .binary_search import BinarySearchTemplate
from .sliding_window import SlidingWindowTemplate
from .shortest_path import ShortestPathTemplate

# Order matters: first match wins (currently only one per goal, but keep extensible)
ALL_TEMPLATES = [
    BinarySearchTemplate(),
    SlidingWindowTemplate(),
    ShortestPathTemplate(),
]

__all__ = [
    "BinarySearchTemplate",
    "SlidingWindowTemplate",
    "ShortestPathTemplate",
    "ALL_TEMPLATES",
]