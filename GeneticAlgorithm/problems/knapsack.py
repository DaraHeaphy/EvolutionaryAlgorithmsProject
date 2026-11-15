# 0/1 knapsack: bit i = 1 means item i is packed
from typing import List
from .base import Problem


class Knapsack(Problem):
    """Maximise total value without exceeding capacity.
    Overweight genomes are penalised in proportion to the excess weight."""

    def __init__(self, values: List[float], weights: List[float], capacity: float, penalty: float = None):
        assert len(values) == len(weights)
        self.values = values
        self.weights = weights
        self.capacity = capacity
        self.genome_length = len(values)
        self.max_fitness = None   # optimum unknown in general
        # Default penalty: the best value-per-weight ratio, so adding weight never pays off
        self.penalty = penalty if penalty is not None else max(v / w for v, w in zip(values, weights))

    def total_value(self, genome: List[int]) -> float:
        return sum(v for v, g in zip(self.values, genome) if g)

    def total_weight(self, genome: List[int]) -> float:
        return sum(w for w, g in zip(self.weights, genome) if g)

    def evaluate(self, genome: List[int]) -> float:
        value = self.total_value(genome)
        excess = self.total_weight(genome) - self.capacity
        if excess > 0:
            return max(0.0, value - self.penalty * excess)
        return value
