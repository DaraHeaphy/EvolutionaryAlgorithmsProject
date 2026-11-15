from GeneticAlgorithm.config import Config
from GeneticAlgorithm.cycle import SteadyStateGA
from GeneticAlgorithm.problems.onemax import OneMax
from GeneticAlgorithm.problems.knapsack import Knapsack

def run_onemax():
    print("\n=== OneMax ===")
    for length in (5, 10, 20):
        problem = OneMax(length)
        config = Config(population_size=max(10, 2 * length), max_generations=50, verbose=False)
        ga = SteadyStateGA(problem, config)
        best = ga.run()
        gens = ga.history[-1][0]
        print(f"length {length:3d} | pop {config.population_size:3d} | "
              f"best {best} | generations {gens}")


def run_knapsack():
    print("\n=== Knapsack ===")
    values  = [10, 5, 15, 7, 6, 18, 3, 12]
    weights = [ 2, 3,  5, 7, 1,  4, 1,  6]
    problem = Knapsack(values, weights, capacity=15)
    config = Config(population_size=30, max_generations=30, seed=1, verbose=False)
    best = SteadyStateGA(problem, config).run()
    print("Best:", best)
    print("Weight:", problem.total_weight(best.genome), "/", problem.capacity,
          "| Value:", problem.total_value(best.genome))


if __name__ == "__main__":
    run_onemax()
    # run_knapsack()
