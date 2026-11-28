from GeneticAlgorithm.config import Config
from GeneticAlgorithm.cycle import SteadyStateGA
from GeneticAlgorithm.problems.onemax import OneMax
from GeneticAlgorithm.problems.knapsack import Knapsack
from GeneticAlgorithm.problems.ttp import TTP, TTPInstance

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


def run_ttp(name: str = "NL6", budget: int = 20000, seed: int = 1):
    print(f"\n=== Travelling Tournament Problem: {name} ===")
    problem = TTP(TTPInstance.load(name))
    config = Config(population_size=100, mutation_rate=1.0, max_evaluations=budget, seed=seed, verbose=False)
    best = SteadyStateGA(problem, config).run()
    sc = problem.score(best.genome)
    print(f"distance {sc['distance']} (best known {problem.instance.best_known}) | "
          f"AtMost breaks {sc['atmost']} | NoRepeat breaks {sc['norepeat']}")
    opp, home = problem.decode(best.genome)
    for t in range(problem.n):
        print(f"team {t:2d}: " + " ".join(f"{'+' if home[t][s] else '@'}{opp[t][s]}" for s in range(problem.slots)))


if __name__ == "__main__":
    run_onemax()
    # run_knapsack()
    run_ttp()
