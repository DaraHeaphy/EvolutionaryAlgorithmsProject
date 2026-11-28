# should define the attributes of an individual in the population
import random
from typing import Any, List, Optional


class Individual:
    """A single candidate solution: a genome plus its fitness score.

    The genome can be any object with a .copy() method (a bit-string list for
    OneMax/knapsack, a TTPGenome for the TTP); the problem decides its shape.
    """

    def __init__(self, genome: Any):
        self.genome = genome
        self.fitness: Optional[float] = None   # None until evaluated

    @classmethod
    def random(cls, length: int) -> "Individual":
        """Random bit-string individual (kept for the bit-string problems)."""
        return cls([random.randint(0, 1) for _ in range(length)])

    def copy(self) -> "Individual":
        # New genome object so a child never shares its genome with a parent
        clone = Individual(self.genome.copy())
        clone.fitness = self.fitness
        return clone

    def __repr__(self) -> str:
        g = self.genome
        if isinstance(g, list) and all(b in (0, 1) for b in g):
            g = "".join(map(str, g))
        return f"Individual({g}, fitness={self.fitness})"
