import random
from typing import List
from .individual import Individual
from .node import Node, FUNCTIONS
from .problems.base import Problem


# ---- tree creation (week 2 slides 12-15) ----

def full(depth: int, terminals: list) -> Node:
    """Only functions until max depth, then only terminals: bushy trees, all leaves at the same depth."""
    if depth == 0:
        return Node(random.choice(terminals))
    return Node(random.choice(FUNCTIONS), full(depth - 1, terminals), full(depth - 1, terminals))


def grow(depth: int, terminals: list) -> Node:
    """Pick from functions AND terminals until max depth, then only terminals: varied shapes."""
    if depth == 0:
        return Node(random.choice(terminals))
    choice = random.choice(FUNCTIONS + terminals)
    if choice in FUNCTIONS:
        return Node(choice, grow(depth - 1, terminals), grow(depth - 1, terminals))
    return Node(choice)


class Population:
    """A list of Individuals plus helpers."""

    def __init__(self, individuals: List[Individual]):
        self.individuals = individuals

    @classmethod
    def ramped_half_and_half(cls, size: int, problem: Problem,
                             min_depth: int, max_depth: int) -> "Population":
        """Spread the population evenly across depths min..max; at each depth,
        half the trees are made with full and half with grow (week 2 slide 15)."""
        depths = list(range(min_depth, max_depth + 1))
        individuals = []
        for i in range(size):
            depth = depths[i % len(depths)]
            method = full if (i // len(depths)) % 2 == 0 else grow
            individuals.append(Individual(method(depth, problem.terminals)))
        pop = cls(individuals)
        for ind in pop.individuals:
            ind.fitness = problem.evaluate(ind.tree)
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
