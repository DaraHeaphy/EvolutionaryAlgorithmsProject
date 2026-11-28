# simple baselines to compare the GA against, using the same problem hooks and budget
import random
from typing import List, Tuple

from .individual import Individual
from .problems.base import Problem


class _BudgetedSearch:
    """Shared bookkeeping: evaluation counting and a best-so-far trace."""

    def __init__(self, problem: Problem, max_evaluations: int, seed: int = None):
        self.problem = problem
        self.max_evaluations = max_evaluations
        self.seed = seed
        self.evaluations = 0
        self.best: Individual = None
        self.trace: List[Tuple[int, float]] = []

    def evaluate(self, ind: Individual) -> None:
        ind.fitness = self.problem.evaluate(ind.genome)
        self.evaluations += 1
        if self.best is None or ind.fitness > self.best.fitness:
            self.best = ind.copy()
            self.trace.append((self.evaluations, ind.fitness))

    def done(self) -> bool:
        target = self.problem.max_fitness
        hit = target is not None and self.best is not None and self.best.fitness >= target
        return self.evaluations >= self.max_evaluations or hit


class RandomSearch(_BudgetedSearch):
    """Score independent random genomes and keep the best."""

    def run(self) -> Individual:
        if self.seed is not None:
            random.seed(self.seed)
        while not self.done():
            self.evaluate(Individual(self.problem.random_genome()))
        return self.best


class HillClimber(_BudgetedSearch):
    """One schedule; apply one mutation move and keep it if it is no worse
    (accepting ties lets it drift across plateaus)."""

    def run(self) -> Individual:
        if self.seed is not None:
            random.seed(self.seed)
        current = Individual(self.problem.random_genome())
        self.evaluate(current)
        while not self.done():
            trial = current.copy()
            self.problem.mutate(trial.genome, 1.0)
            self.evaluate(trial)
            if trial.fitness >= current.fitness:
                current = trial
        return self.best
