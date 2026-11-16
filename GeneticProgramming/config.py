from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """All tunable GP settings in one place (Koza's usual defaults, week 3 slide 6)."""
    population_size: int = 500
    max_generations: int = 50          # 1 generation = population_size children produced
    crossover_rate: float = 0.9        # otherwise reproduction (copy a parent)
    mutation_rate: float = 0.1         # per-child probability of subtree mutation
    tournament_size: int = 3
    init_min_depth: int = 2            # ramped half-and-half depth range
    init_max_depth: int = 6
    max_depth: int = 10                # children deeper than this are rejected (limits bloat)
    seed: Optional[int] = None         # set for repeatable runs
    verbose: bool = True
