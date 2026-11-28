# should define all tunable parameters
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """All tunable GA settings in one place (defaults from L03 slide 11)."""
    population_size: int = 500
    max_generations: int = 50          # 1 generation = population_size children produced
    crossover_rate: float = 0.9
    mutation_rate: float = 0.1         # bit strings: per-bit flip probability; TTP: per-child move probability
    tournament_size: int = 3
    target_fitness: Optional[float] = None   # stop early if reached (None = use problem.max_fitness)
    seed: Optional[int] = None          # set for repeatable runs
    verbose: bool = True
    max_evaluations: Optional[int] = None    # evaluation budget; when set it replaces max_generations
    local_search_steps: int = 0         # memetic GA: hill-climbing moves applied to each child (0 = plain GA)
