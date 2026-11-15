# interface every problem must implement
from typing import List, Optional

class Problem:
    genome_length: int
    max_fitness: Optional[float] = None

    def evaluate(self, genome: List[int]) -> float:
        raise NotImplementedError
