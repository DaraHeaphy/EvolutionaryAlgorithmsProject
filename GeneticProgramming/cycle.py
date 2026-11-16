import random
from typing import List, Tuple
from .config import Config
from .individual import Individual
from .population import Population
from .problems.base import Problem
from .operators import subtree_crossover, subtree_mutation
from .selection import tournament, negative_tournament


class SteadyStateGP:
    """Steady-state GP: children replace members of the existing population
    (two in, two out), and only if they are fitter than the one they replace."""

    def __init__(self, problem: Problem, config: Config):
        self.problem = problem
        self.config = config
        self.population: Population = None
        self.history: List[Tuple[int, float, float, float]] = []   # (generation, best, avg, avg size)

    def evaluate(self, ind: Individual) -> None:
        ind.fitness = self.problem.evaluate(ind.tree)

    def make_children(self) -> Tuple[Individual, Individual]:
        cfg = self.config
        p1 = tournament(self.population, cfg.tournament_size)
        p2 = tournament(self.population, cfg.tournament_size)

        if random.random() < cfg.crossover_rate:
            c1, c2 = subtree_crossover(p1, p2)
        else:
            c1, c2 = p1.copy(), p2.copy()          # reproduction

        children = []
        for child, parent in ((c1, p1), (c2, p2)):
            if random.random() < cfg.mutation_rate:
                subtree_mutation(child, self.problem.terminals)
            # Depth limit (Koza): if a child is too deep, keep a copy of its parent instead
            if child.tree.depth() > cfg.max_depth:
                child = parent.copy()
            if child.fitness is None:
                self.evaluate(child)
            children.append(child)
        return children[0], children[1]

    def insert(self, child: Individual) -> None:
        victim = negative_tournament(self.population, self.config.tournament_size)
        if child.fitness > victim.fitness:
            self.population.replace(victim, child)

    def log(self, gen: int) -> None:
        best = self.population.best().fitness
        avg = self.population.average_fitness()
        avg_size = sum(i.tree.size() for i in self.population.individuals) / len(self.population)
        self.history.append((gen, best, avg, avg_size))
        if self.config.verbose:
            print(f"gen {gen:4d} | best {best:.4f} | avg {avg:.4f} | avg size {avg_size:6.1f}")

    def run(self) -> Individual:
        cfg = self.config
        if cfg.seed is not None:
            random.seed(cfg.seed)

        self.population = Population.ramped_half_and_half(
            cfg.population_size, self.problem, cfg.init_min_depth, cfg.init_max_depth)
        self.log(0)

        # One "generation" = population_size children produced (2 per step)
        steps_per_gen = max(1, cfg.population_size // 2)

        for gen in range(1, cfg.max_generations + 1):
            for _ in range(steps_per_gen):
                for child in self.make_children():
                    self.insert(child)
            self.log(gen)
            if self.problem.solved(self.population.best().tree):
                if cfg.verbose:
                    print(f"Solved (all cases are hits) at generation {gen}")
                break

        return self.population.best()
