# Run from the repo root:  python -m unittest discover -s GeneticAlgorithm/tests -t .
import random
import unittest
from itertools import combinations

from GeneticAlgorithm.baselines import HillClimber, RandomSearch
from GeneticAlgorithm.config import Config
from GeneticAlgorithm.cycle import SteadyStateGA
from GeneticAlgorithm.operators import _ox_child, order_crossover
from GeneticAlgorithm.problems.onemax import OneMax
from GeneticAlgorithm.problems.ttp import TTP, TTPInstance, circle_template


def assert_valid_drr(tc: unittest.TestCase, problem: TTP, opp, home):
    """Every pair meets exactly twice, once at each venue; every team plays once per slot."""
    n, S = problem.n, problem.slots
    tc.assertEqual(S, 2 * (n - 1))
    for s in range(S):
        for t in range(n):
            o = opp[t][s]
            tc.assertNotEqual(o, t)
            tc.assertEqual(opp[o][s], t)                 # opponent agrees on the fixture
            tc.assertNotEqual(home[t][s], home[o][s])    # exactly one of them is at home
    for a, b in combinations(range(n), 2):
        a_home = [s for s in range(S) if opp[a][s] == b and home[a][s]]
        b_home = [s for s in range(S) if opp[a][s] == b and not home[a][s]]
        tc.assertEqual((len(a_home), len(b_home)), (1, 1), f"pair {a},{b}")


# The 4-team season on slide 3 (DUB=0, COR=1, GAL=2, LIM=3), scored on NL4 distances.
# (opponent, at home?) per round
SLIDE_SEASON = {
    0: [(1, 1), (2, 0), (3, 1), (1, 0), (2, 1), (3, 0)],
    1: [(0, 0), (3, 1), (2, 1), (0, 1), (3, 0), (2, 0)],
    2: [(3, 1), (0, 1), (1, 0), (3, 0), (0, 0), (1, 1)],
    3: [(2, 0), (1, 0), (0, 0), (2, 1), (1, 1), (0, 1)],
}
# Worked by hand with NL4: DUB 4678 + COR 2287 + GAL 2011 + LIM 2134
SLIDE_SEASON_DISTANCE = 11110


class TestTemplate(unittest.TestCase):
    def test_circle_method_is_a_round_robin(self):
        for n in (4, 6, 8, 10, 16):
            rounds = circle_template(n)
            self.assertEqual(len(rounds), n - 1)
            pairs = set()
            for rnd in rounds:
                seen = [p for g in rnd for p in g]
                self.assertEqual(sorted(seen), list(range(n)))   # each position once per round
                pairs.update(frozenset(g) for g in rnd)
            self.assertEqual(len(pairs), n * (n - 1) // 2)       # every pair exactly once


class TestDecode(unittest.TestCase):
    def test_every_random_genome_is_a_valid_double_round_robin(self):
        random.seed(0)
        for name in ("NL4", "NL6", "NL10", "CIRC8"):
            problem = TTP(TTPInstance.load(name))
            for _ in range(200):
                assert_valid_drr(self, problem, *problem.decode(problem.random_genome()))

    def test_operators_keep_genomes_valid(self):
        random.seed(1)
        problem = TTP(TTPInstance.load("NL8"))
        g1, g2 = problem.random_genome(), problem.random_genome()
        for _ in range(300):
            g1, g2 = problem.crossover(g1, g2)
            problem.mutate(g1, 1.0); problem.mutate(g2, 1.0)
            for g in (g1, g2):
                self.assertEqual(sorted(g.team_perm), list(range(problem.n)))
                self.assertEqual(sorted(g.round_order), list(range(problem.slots)))
                assert_valid_drr(self, problem, *problem.decode(g))

    def test_genome_size(self):
        self.assertEqual(TTP(TTPInstance.load("NL4")).genome_length, 4 + 6 + 6)
        self.assertEqual(TTP(TTPInstance.load("NL10")).genome_length, 10 + 18 + 45)


class TestScoring(unittest.TestCase):
    def setUp(self):
        self.problem = TTP(TTPInstance.load("NL4"))
        self.opp = [[o for o, _ in SLIDE_SEASON[t]] for t in range(4)]
        self.home = [[bool(h) for _, h in SLIDE_SEASON[t]] for t in range(4)]

    def test_slide_season_is_valid(self):
        assert_valid_drr(self, self.problem, self.opp, self.home)

    def test_distance_matches_hand_calculation(self):
        self.assertEqual(self.problem.distance(self.opp, self.home), SLIDE_SEASON_DISTANCE)

    def test_slide_season_breaks_no_rules(self):
        self.assertEqual(self.problem.violations(self.opp, self.home), (0, 0))

    def test_atmost_counts_extra_games_in_a_run(self):
        home = [row[:] for row in self.home]
        home[0] = [True, True, True, True, True, False]            # run of 5 with limit 3 -> 2 breaks
        atmost, _ = self.problem.violations(self.opp, home)
        self.assertGreaterEqual(atmost, 2)
        strict = TTP(TTPInstance.load("NL4"), max_streak=1)
        self.assertGreater(strict.violations(self.opp, self.home)[0], 0)

    def test_norepeat_counts_each_back_to_back_pair_once(self):
        # Copy round 4's pairings into round 5 (DUB v COR and GAL v LIM twice in a row):
        # that is one repeat for each of the two pairs.
        opp = [row[:] for row in self.opp]
        for t in range(4):
            opp[t][4] = opp[t][3]
        _, norepeat = self.problem.violations(opp, self.home)
        self.assertEqual(norepeat, 2)

    def test_circ_distances(self):
        inst = TTPInstance.load("CIRC6")
        self.assertEqual(inst.D[0][3], 3)
        self.assertEqual(inst.D[0][5], 1)
        self.assertEqual(inst.best_known, 64)


class TestOperators(unittest.TestCase):
    def test_order_crossover_worked_example(self):
        # From the slide notes: keep positions 1..2 of p1, fill from p2 in order
        self.assertEqual(_ox_child(list("ABCD"), list("DCBA"), 1, 3), list("DBCA"))

    def test_order_crossover_gives_permutations(self):
        random.seed(2)
        for _ in range(500):
            p1 = random.sample(range(10), 10); p2 = random.sample(range(10), 10)
            for c in order_crossover(p1, p2):
                self.assertEqual(sorted(c), list(range(10)))


class TestSearch(unittest.TestCase):
    def test_same_seed_same_run(self):
        inst = TTPInstance.load("NL6")
        runs = []
        for _ in range(2):
            cfg = Config(population_size=30, mutation_rate=1.0, max_evaluations=2000, seed=42, verbose=False)
            ga = SteadyStateGA(TTP(inst), cfg)
            ga.run()
            runs.append(ga.trace)
        self.assertEqual(runs[0], runs[1])

    def test_budget_is_respected(self):
        inst = TTPInstance.load("NL6")
        cfg = Config(population_size=30, mutation_rate=1.0, max_evaluations=1234, seed=3, verbose=False)
        ga = SteadyStateGA(TTP(inst), cfg); ga.run()
        self.assertEqual(ga.evaluations, 1234)
        for algo in (RandomSearch, HillClimber):
            s = algo(TTP(inst), 1234, seed=3); s.run()
            self.assertLessEqual(s.evaluations, 1234)

    def test_ga_finds_nl4_best_known(self):
        # NL4's best-known value (8276) is reachable: with 4 teams the encoding covers every schedule.
        problem = TTP(TTPInstance.load("NL4"))
        cfg = Config(population_size=50, mutation_rate=1.0, max_evaluations=20000, seed=7, verbose=False)
        best = SteadyStateGA(problem, cfg).run()
        sc = problem.score(best.genome)
        self.assertTrue(sc["feasible"])
        self.assertEqual(sc["distance"], 8276)

    def test_bit_string_problems_still_work(self):
        best = SteadyStateGA(OneMax(20), Config(population_size=40, max_generations=50, seed=1, verbose=False)).run()
        self.assertEqual(best.fitness, 20)


if __name__ == "__main__":
    unittest.main()
