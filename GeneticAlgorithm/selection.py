# tournament (maybe others later)
import random
from .individual import Individual
from .population import Population

# used to select k individuals at random and return the fittest. used to select parents
def tournament(population: Population, k: int) -> Individual:
    contestants = random.sample(population.individuals, k)
    return max(contestants, key=lambda i: i.fitness)

# used to select k individuals at random and return the weakest, used to replace
def negative_tournament(population: Population, k: int) -> Individual:
    contestants = random.sample(population.individuals, k)
    return min(contestants, key=lambda i: i.fitness)

