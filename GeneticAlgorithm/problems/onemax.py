# OneMax: evolve a bit-string of all 1s 
from typing import List
from .base import Problem


class OneMax(Problem):
    """Fitness = number of 1s in the genome. The optimum is all 1s,
    so max_fitness = genome_length and the GA can stop once it gets there."""

    def __init__(self, length: int):
        self.genome_length = length
        self.max_fitness = length

    def evaluate(self, genome: List[int]) -> float:
        return sum(genome)
