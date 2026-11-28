# runs the steady-state selection cycle
import random
from typing import List, Optional, Tuple
from .config import Config
from .individual import Individual
from .population import Population
from .problems.base import Problem
from .selection import tournament, negative_tournament


class BudgetExhausted(Exception):
    """Raised internally when the evaluation budget runs out mid-step."""


class SteadyStateGA:
    """Steady-state GA: children replace members of the existing population
    (two in, two out), and only if they are fitter than the one they replace.

    Genome creation, crossover and mutation are delegated to the problem, so
    the same loop runs bit-string problems and the TTP.
    """

    def __init__(self, problem: Problem, config: Config):
        self.problem = problem
        self.config = config
        self.population: Population = None
        self.history: List[Tuple[int, float, float]] = []   # (generation, best, avg)
        self.evaluations = 0
        self.best_fitness: Optional[float] = None
        self.trace: List[Tuple[int, float]] = []   # (evaluations used, best fitness so far) at each improvement

    # --- evaluation and budget -------------------------------------------
    def evaluate(self, ind: Individual) -> None:
        budget = self.config.max_evaluations
        if budget is not None and self.evaluations >= budget:
            raise BudgetExhausted
        ind.fitness = self.problem.evaluate(ind.genome)
        self.evaluations += 1
        if self.best_fitness is None or ind.fitness > self.best_fitness:
            self.best_fitness = ind.fitness
            self.trace.append((self.evaluations, ind.fitness))

    def target(self):
        if self.config.target_fitness is not None:
            return self.config.target_fitness
        return self.problem.max_fitness

    # --- one step ------------------------------------------------------------
    def local_search(self, child: Individual) -> Individual:
        """Memetic step: a few first-improvement hill-climbing moves."""
        for _ in range(self.config.local_search_steps):
            trial = child.copy()
            self.problem.mutate(trial.genome, 1.0)
            self.evaluate(trial)
            if trial.fitness >= child.fitness:
                child = trial
        return child

    def make_children(self) -> List[Individual]:
        cfg = self.config
        p1 = tournament(self.population, cfg.tournament_size)
        p2 = tournament(self.population, cfg.tournament_size)

        if random.random() < cfg.crossover_rate:
            g1, g2 = self.problem.crossover(p1.genome, p2.genome)
        else:
            g1, g2 = p1.genome.copy(), p2.genome.copy()   # reproduction

        children = []
        for g in (g1, g2):
            self.problem.mutate(g, cfg.mutation_rate)
            child = Individual(g)
            self.evaluate(child)
            if cfg.local_search_steps:
                child = self.local_search(child)
            children.append(child)
        return children

    def insert(self, child: Individual) -> None:
        victim = negative_tournament(self.population, self.config.tournament_size)
        if child.fitness > victim.fitness:
            self.population.replace(victim, child)

    def log(self, gen: int) -> None:
        best = self.population.best().fitness
        avg = self.population.average_fitness()
        self.history.append((gen, best, avg))
        if self.config.verbose:
            print(f"gen {gen:4d} | evals {self.evaluations:7d} | best {best:10.2f} | avg {avg:10.2f}")

    # --- main loop -----------------------------------------------------------
    def run(self) -> Individual:
        cfg = self.config
        if cfg.seed is not None:
            random.seed(cfg.seed)

        self.population = Population([])
        for _ in range(cfg.population_size):
            ind = Individual(self.problem.random_genome())
            self.evaluate(ind)
            self.population.individuals.append(ind)
        self.log(0)
        target = self.target()

        # One "generation" = population_size children produced (2 per step).
        # With an evaluation budget, the budget decides when to stop instead.
        steps_per_gen = max(1, cfg.population_size // 2)
        max_gens = cfg.max_generations if cfg.max_evaluations is None else 10 ** 9

        try:
            for gen in range(1, max_gens + 1):
                for _ in range(steps_per_gen):
                    for child in self.make_children():
                        self.insert(child)
                self.log(gen)
                if target is not None and self.population.best().fitness >= target:
                    if cfg.verbose:
                        print(f"Target fitness {target} reached at generation {gen}")
                    break
        except BudgetExhausted:
            self.log(len(self.history))

        return self.population.best()
