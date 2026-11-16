import random
from GeneticProgramming.config import Config
from GeneticProgramming.cycle import SteadyStateGP
from GeneticProgramming.problems.symbolic_regression import SymbolicRegression, quartic


def run_quartic():
    """Koza's quartic: find x^4 + x^3 + x^2 + x from 20 sample points in [-1, 1],
    using terminal set {x} and function set {+, -, *, %}."""
    print("\n=== Symbolic regression: x^4 + x^3 + x^2 + x ===")
    random.seed(1)   # seeds both the fitness cases and the run
    problem = SymbolicRegression(quartic, num_cases=20)
    config = Config(population_size=500, max_generations=50, verbose=True)
    gp = SteadyStateGP(problem, config)
    best = gp.run()
    print("Best:", best.tree)
    print(f"Size {best.tree.size()} | depth {best.tree.depth()} | "
          f"error {problem.raw_fitness(best.tree):.6f} | hits {problem.hits(best.tree)}/{len(problem.xs)}")


if __name__ == "__main__":
    run_quartic()
