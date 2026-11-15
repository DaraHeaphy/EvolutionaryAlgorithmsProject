# define the population for the algorithm
from typing import List
from .individual import Individual
from .problems.base import Problem


class Population:
    """A list of Individuals plus helpers."""

    def __init__(self, individuals: List[Individual]):
        self.individuals = individuals

    @classmethod
    def initialise(cls, size: int, problem: Problem) -> "Population":
        pop = cls([Individual.random(problem.genome_length) for _ in range(size)])
        for ind in pop.individuals:
            ind.fitness = problem.evaluate(ind.genome)
        return pop

    def best(self) -> Individual:
        return max(self.individuals, key=lambda i: i.fitness)

    def worst(self) -> Individual:
        return min(self.individuals, key=lambda i: i.fitness)

    def average_fitness(self) -> float:
        return sum(i.fitness for i in self.individuals) / len(self.individuals)

    def replace(self, old: Individual, new: Individual) -> None:
        # Identity check (not ==) so we replace that exact object
        for idx, ind in enumerate(self.individuals):
            if ind is old:
                self.individuals[idx] = new
                return
        raise ValueError("Individual to replace is not in the population")

    def __len__(self) -> int:
        return len(self.individuals)
