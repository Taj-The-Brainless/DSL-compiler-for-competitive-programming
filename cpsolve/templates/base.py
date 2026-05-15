"""
Base classes and exceptions for all templates.
"""

from abc import ABC, abstractmethod


class TemplateError(Exception):
    """Raised when no suitable template is found or when template generation fails."""
    pass


class Template(ABC):
    """Abstract base class for all code generation templates."""

    NAME = "base"

    @staticmethod
    @abstractmethod
    def matches(parsed: dict) -> bool:
        """Return True if this template can handle the given parsed DSL."""
        pass

    @abstractmethod
    def generate(self, parsed: dict) -> str:
        """Generate Python source code from the parsed DSL dictionary."""
        pass