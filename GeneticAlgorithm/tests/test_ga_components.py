# Run from the repo root:  python -m unittest discover -s GeneticAlgorithm/tests -t .
# Complements test_ttp.py: selection, the remaining operators, baselines,
# the memetic step's budget accounting and the feasible-schedule tracker.
import random
import unittest

from GeneticAlgorithm.baselines import HillClimber, RandomSearch
from GeneticAlgorithm.config import Config
from GeneticAlgorithm.cycle import SteadyStateGA
from GeneticAlgorithm.individual import Individual
from GeneticAlgorithm.operators import one_point, swap_two, uniform
from GeneticAlgorithm.population import Population
from GeneticAlgorithm.problems.ttp import TTP, TTPInstance
from GeneticAlgorithm.selection import negative_tournament, tournament
from GeneticAlgorithm.tracking import FeasibleTracker


def population_with(fitnesses):
    inds = []
    for f in fitnesses:
        ind = Individual([0])
        ind.fitness = f
        inds.append(ind)
    return Population(inds)


class TestSelection(unittest.TestCase):
    def test_tournament_of_whole_population_picks_fittest(self):
        random.seed(0)
        self.assertEqual(tournament(population_with([5, -2, 9, 7]), 4).fitness, 9)

    def test_negative_tournament_of_whole_population_picks_weakest(self):
        random.seed(0)
        self.assertEqual(negative_tournament(population_with([5, -2, 9, 7]), 4).fitness, -2)

    def test_tournament_winner_is_best_of_its_contestants(self):
        random.seed(1)
        pop = population_with(list(range(20)))
        wins = [tournament(pop, 3).fitness for _ in range(2000)]
        self.assertGreater(min(wins), 0)     # the worst individual can never win a 3-way tournament
        self.assertGreater(sum(wins) / len(wins), 9.5)   # selection pressure: mean winner above average


class TestOperators(unittest.TestCase):
    def test_uniform_children_are_complementary(self):
        random.seed(2)
        a, b = [0] * 40, [1] * 40
        c1, c2 = uniform(a, b)
        self.assertEqual([x + y for x, y in zip(c1, c2)], [1] * 40)   # each gene goes to exactly one child
        self.assertTrue(0 < sum(c1) < 40)

    def test_one_point_children_mix_both_parents(self):
        random.seed(3)
        c1, c2 = one_point([0] * 10, [1] * 10)
        self.assertTrue(0 < sum(c1) < 10)
        self.assertEqual(sum(c1) + sum(c2), 10)

    def test_swap_two_changes_exactly_two_positions(self):
        random.seed(4)
        for _ in range(1000):
            seq = list(range(8))
            swap_two(seq)
            self.assertEqual(sorted(seq), list(range(8)))
            self.assertEqual(sum(x != i for i, x in enumerate(seq)), 2)


class TestBaselines(unittest.TestCase):
    def setUp(self):
        self.problem = TTP(TTPInstance.load("NL6"))
        self.problem.max_fitness = None      # never stop early, so the budget is the only stop

    def test_budget_is_exact(self):
        for cls in (RandomSearch, HillClimber):
            solver = cls(self.problem, 500, seed=5)
            solver.run()
            self.assertEqual(solver.evaluations, 500)

    def test_hill_climber_trace_never_gets_worse(self):
        solver = HillClimber(self.problem, 2000, seed=6)
        solver.run()
        fits = [f for _, f in solver.trace]
        self.assertEqual(fits, sorted(fits))   # fitness = -cost, so it only rises

    def test_same_seed_same_baseline_run(self):
        a = RandomSearch(self.problem, 300, seed=7); a.run()
        b = RandomSearch(self.problem, 300, seed=7); b.run()
        self.assertEqual(a.trace, b.trace)


class TestMemetic(unittest.TestCase):
    def test_local_search_evaluations_count_against_budget(self):
        problem = TTP(TTPInstance.load("NL6"))
        problem.max_fitness = None
        cfg = Config(population_size=20, mutation_rate=1.0, max_evaluations=1000,
                     local_search_steps=5, seed=8, verbose=False)
        ga = SteadyStateGA(problem, cfg)
        ga.run()
        self.assertEqual(ga.evaluations, 1000)


class TestFeasibleTracker(unittest.TestCase):
    def test_scores_match_ttp_evaluate(self):
        problem = TTP(TTPInstance.load("NL8"))
        tracker = FeasibleTracker(problem)
        random.seed(9)
        for _ in range(300):
            g = problem.random_genome()
            self.assertEqual(tracker.evaluate(g.copy()), problem.evaluate(g.copy()))

    def test_best_feasible_is_feasible_and_trace_improves(self):
        problem = TTP(TTPInstance.load("NL6"))
        tracker = FeasibleTracker(problem)
        cfg = Config(population_size=50, mutation_rate=1.0, max_evaluations=5000, seed=10, verbose=False)
        SteadyStateGA(tracker, cfg).run()
        self.assertIsNotNone(tracker.best_feasible)
        sc = problem.score(tracker.best_feasible_genome)
        self.assertTrue(sc["feasible"])
        self.assertEqual(sc["distance"], tracker.best_feasible)
        dists = [d for _, d in tracker.trace]
        self.assertEqual(dists, sorted(dists, reverse=True))

    def test_counts_every_evaluation(self):
        problem = TTP(TTPInstance.load("NL6"))
        problem.max_fitness = None
        tracker = FeasibleTracker(problem)
        cfg = Config(population_size=20, mutation_rate=1.0, max_evaluations=777, seed=11, verbose=False)
        ga = SteadyStateGA(tracker, cfg)
        ga.run()
        self.assertEqual(tracker.evaluations, ga.evaluations)


class TestLeagueOfIreland(unittest.TestCase):
    def test_instance_loads_symmetric_with_no_best_known(self):
        inst = TTPInstance.load("LOI10")
        self.assertEqual(inst.n, 10)
        self.assertIsNone(inst.best_known)
        for i in range(10):
            self.assertEqual(inst.D[i][i], 0)
            for j in range(10):
                self.assertEqual(inst.D[i][j], inst.D[j][i])
        self.assertEqual(inst.D[0][6], 3)       # Dalymount Park - Tolka Park
        self.assertEqual(inst.D[1][9], 400)     # Brandywell - RSC Waterford

    def test_random_genomes_decode_to_valid_double_round_robins(self):
        from GeneticAlgorithm.tests.test_ttp import assert_valid_drr
        problem = TTP(TTPInstance.load("LOI10"))
        random.seed(12)
        for _ in range(200):
            assert_valid_drr(self, problem, *problem.decode(problem.random_genome()))


if __name__ == "__main__":
    unittest.main()
