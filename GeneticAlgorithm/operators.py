# genetic operators
import random
from typing import Tuple
from .individual import Individual


def one_point_crossover(p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
    """Swap tails at a random cut point (L03 slide 3).
    Cut is in 1..len-1 so each child gets at least one gene from each parent."""
    n = len(p1.genome)
    if n < 2:
        return p1.copy(), p2.copy()
    cut = random.randint(1, n - 1)
    c1 = Individual(p1.genome[:cut] + p2.genome[cut:])
    c2 = Individual(p2.genome[:cut] + p1.genome[cut:])
    return c1, c2


def bit_flip_mutation(ind: Individual, rate: float) -> None:
    """Flip each bit independently with probability `rate` (in place)."""
    for i in range(len(ind.genome)):
        if random.random() < rate:
            ind.genome[i] = 1 - ind.genome[i]
    ind.fitness = None   # genome changed, so old fitness is stale
