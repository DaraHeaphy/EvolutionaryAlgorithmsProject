# Records the best FEASIBLE schedule found during a run.
"""
The GA and baselines keep the best penalised cost, which can belong to a
schedule that still breaks AtMost or NoRepeat. For reporting we want the
best schedule that breaks no rules, and when it was found. FeasibleTracker
wraps a TTP problem: it scores genomes exactly as TTP.evaluate does (repair
first if enabled, then cost) and records every improvement in the best
feasible distance. Everything else is passed straight through to the problem,
so the GA and baselines run unchanged.
"""
from typing import List, Optional, Tuple

from .problems.ttp import TTP, TTPGenome


class FeasibleTracker:
    def __init__(self, problem: TTP):
        self.problem = problem
        self.evaluations = 0
        self.best_feasible: Optional[int] = None            # best distance with zero breaks
        self.best_feasible_genome: Optional[TTPGenome] = None
        self.evals_to_best_known: Optional[int] = None
        self.trace: List[Tuple[int, int]] = []              # (evaluations used, best feasible distance)

    def __getattr__(self, name):
        # Only called for attributes not defined here: delegate to the problem
        return getattr(self.problem, name)

    def evaluate(self, g: TTPGenome) -> float:
        p = self.problem
        if p.repair_enabled:
            p.repair(g)                                     # same order as TTP.evaluate
        sc = p.score(g)
        self.evaluations += 1
        if sc["feasible"] and (self.best_feasible is None or sc["distance"] < self.best_feasible):
            self.best_feasible = sc["distance"]
            self.best_feasible_genome = g.copy()
            self.trace.append((self.evaluations, sc["distance"]))
            best_known = p.instance.best_known
            if best_known is not None and self.evals_to_best_known is None and sc["distance"] <= best_known:
                self.evals_to_best_known = self.evaluations
        return -sc["cost"]
