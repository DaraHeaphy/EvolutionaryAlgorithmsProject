# interface every problem must implement
import random
from typing import Any, List, Optional, Tuple

from ..operators import bit_flip, one_point


class Problem:
    """A problem the GA can solve.

    The GA itself never looks inside a genome: it asks the problem to create,
    recombine, mutate and score genomes. The defaults below are the original
    bit-string behaviour, so OneMax and knapsack only need `evaluate`.
    Fitness is always maximised; problems that minimise a cost return -cost.
    """
    genome_length: int
    max_fitness: Optional[float] = None

    def evaluate(self, genome: Any) -> float:
        raise NotImplementedError

    def random_genome(self) -> Any:
        return [random.randint(0, 1) for _ in range(self.genome_length)]

    def crossover(self, g1: Any, g2: Any) -> Tuple[Any, Any]:
        return one_point(g1, g2)

    def mutate(self, genome: Any, rate: float) -> None:
        """Mutate `genome` in place."""
        bit_flip(genome, rate)
