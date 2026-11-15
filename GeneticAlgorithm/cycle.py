# runs the steady-state selection cycle
import random
from typing import List, Tuple
from .config import Config
from .individual import Individual
from .population import Population
from .problems.base import Problem
from .operators import one_point_crossover, bit_flip_mutation
from .selection import tournament, negative_tournament


class SteadyStateGA:
    """Steady-state GA: children replace members of the existing population
    (two in, two out), and only if they are fitter than the one they replace."""

    def __init__(self, problem: Problem, config: Config):
        self.problem = problem
        self.config = config
        self.population: Population = None
        self.history: List[Tuple[int, float, float]] = []   # (generation, best, avg)

    def evaluate(self, ind: Individual) -> None:
        ind.fitness = self.problem.evaluate(ind.genome)

    def target(self):
        if self.config.target_fitness is not None:
            return self.config.target_fitness
        return self.problem.max_fitness

    def make_children(self) -> Tuple[Individual, Individual]:
        cfg = self.config
        p1 = tournament(self.population, cfg.tournament_size)
        p2 = tournament(self.population, cfg.tournament_size)

        if random.random() < cfg.crossover_rate:
            c1, c2 = one_point_crossover(p1, p2)
        else:
            c1, c2 = p1.copy(), p2.copy()          # reproduction

        bit_flip_mutation(c1, cfg.mutation_rate)
        bit_flip_mutation(c2, cfg.mutation_rate)
        self.evaluate(c1)
        self.evaluate(c2)
        return c1, c2

    def insert(self, child: Individual) -> None:
        victim = negative_tournament(self.population, self.config.tournament_size)
        if child.fitness > victim.fitness:
            self.population.replace(victim, child)

    def log(self, gen: int) -> None:
        best = self.population.best().fitness
        avg = self.population.average_fitness()
        self.history.append((gen, best, avg))
        if self.config.verbose:
            print(f"gen {gen:4d} | best {best:8.2f} | avg {avg:8.2f}")

    def run(self) -> Individual:
        cfg = self.config
        if cfg.seed is not None:
            random.seed(cfg.seed)

        self.population = Population.initialise(cfg.population_size, self.problem)
        self.log(0)
        target = self.target()

        # One "generation" = population_size children produced (2 per step)
        steps_per_gen = max(1, cfg.population_size // 2)

        for gen in range(1, cfg.max_generations + 1):
            for _ in range(steps_per_gen):
                for child in self.make_children():
                    self.insert(child)
            self.log(gen)
            if target is not None and self.population.best().fitness >= target:
                if cfg.verbose:
                    print(f"Target fitness {target} reached at generation {gen}")
                break

        return self.population.best()
