# should define the attributes of an individual in the population
import random
from typing import List, Optional


class Individual:
    """A single candidate solution: a bit-string genome plus its fitness score."""

    def __init__(self, genome: List[int]):
        self.genome = genome
        self.fitness: Optional[float] = None   # None until evaluated

    @classmethod
    def random(cls, length: int) -> "Individual":
        return cls([random.randint(0, 1) for _ in range(length)])

    def copy(self) -> "Individual":
        # New list so a child never shares its genome with a parent
        clone = Individual(self.genome[:])
        clone.fitness = self.fitness
        return clone

    def __repr__(self) -> str:
        bits = "".join(map(str, self.genome))
        return f"Individual({bits}, fitness={self.fitness})"
