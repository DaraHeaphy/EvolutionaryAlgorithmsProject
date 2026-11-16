import math
import random
from typing import Callable, List
from .base import Problem
from ..node import Node


class SymbolicRegression(Problem):
    """Raw fitness = sum of |error| over the fitness cases (0 is best, so it is also
    the standardized fitness). Returned fitness is adjusted = 1 / (1 + error),
    which lies in (0, 1] and is bigger-is-better, like the GA's.
    A hit is a case with |error| < hit_tolerance; success = every case is a hit."""

    def __init__(self, target: Callable[[float], float], num_cases: int = 20,
                 low: float = -1.0, high: float = 1.0, hit_tolerance: float = 0.01,
                 terminals: List = None):
        self.target = target
        self.terminals = terminals or ["x"]
        self.hit_tolerance = hit_tolerance
        # Fitness cases are drawn once and stay fixed for the whole run
        self.xs = [random.uniform(low, high) for _ in range(num_cases)]
        self.ys = [target(x) for x in self.xs]

    def errors(self, tree: Node) -> List[float]:
        errs = []
        for x, y in zip(self.xs, self.ys):
            try:
                out = tree.evaluate(x)
            except OverflowError:
                out = math.inf
            errs.append(abs(out - y) if math.isfinite(out) else math.inf)
        return errs

    def raw_fitness(self, tree: Node) -> float:
        return sum(self.errors(tree))

    def hits(self, tree: Node) -> int:
        return sum(e < self.hit_tolerance for e in self.errors(tree))

    def evaluate(self, tree: Node) -> float:
        return 1.0 / (1.0 + self.raw_fitness(tree))   # inf error -> fitness 0

    def solved(self, tree: Node) -> bool:
        return self.hits(tree) == len(self.xs)


def quartic(x: float) -> float:
    return x**4 + x**3 + x**2 + x
