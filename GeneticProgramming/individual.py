from typing import Optional
from .node import Node


class Individual:
    """A single candidate solution: a program tree plus its fitness score."""

    def __init__(self, tree: Node):
        self.tree = tree
        self.fitness: Optional[float] = None   # None until evaluated

    def copy(self) -> "Individual":
        # Deep copy so a child never shares nodes with a parent
        clone = Individual(self.tree.copy())
        clone.fitness = self.fitness
        return clone

    def __repr__(self) -> str:
        return f"Individual({self.tree}, fitness={self.fitness})"
