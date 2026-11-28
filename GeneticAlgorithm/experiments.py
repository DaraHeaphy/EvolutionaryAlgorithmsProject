# experiment runner: repeated seeded runs of the GA and baselines on TTP instances
"""
Usage (from the repo root):
    python -m GeneticAlgorithm.experiments --instances NL4 NL6 CIRC6 --runs 30 --budget 20000

For every instance and algorithm, run i uses seed = base_seed + i, so any
single run can be reproduced. Writes to results/<tag>/:
    runs.csv            one row per run (final distance, breaks, feasibility, evals to best-known)
    summary.csv / .md   best, worst, mean, median, std, feasibility rate, gap to best-known
    stats.md            Wilcoxon rank-sum tests of the GA against each other algorithm
    convergence_<inst>.png  median best cost vs evaluations, shaded 25-75% band
"""
import argparse
import csv
import json
import statistics
import time
from pathlib import Path
from typing import Callable, Dict, List

import numpy as np
from scipy.stats import ranksums

from .baselines import HillClimber, RandomSearch
from .config import Config
from .cycle import SteadyStateGA
from .problems.ttp import TTP, TTPInstance

ALGORITHMS = ["GA", "GA-noX", "GA-repair", "HillClimber", "RandomSearch"]


def ga_config(budget: int, seed: int, **overrides) -> Config:
    cfg = dict(population_size=100, crossover_rate=0.9, mutation_rate=1.0, tournament_size=3,
               max_evaluations=budget, seed=seed, verbose=False)
    cfg.update(overrides)
    return Config(**cfg)


def run_one(algo: str, instance: TTPInstance, budget: int, seed: int, max_streak: int):
    """Run one algorithm once; return (best genome, its score, trace of (evals, best cost))."""
    repair = algo == "GA-repair"
    problem = TTP(instance, max_streak=max_streak, repair=repair)
    if algo.startswith("GA"):
        overrides = {"crossover_rate": 0.0} if algo == "GA-noX" else {}
        if algo == "GA-memetic":
            overrides["local_search_steps"] = 5
        solver = SteadyStateGA(problem, ga_config(budget, seed, **overrides))
    elif algo == "HillClimber":
        solver = HillClimber(problem, budget, seed)
    elif algo == "RandomSearch":
        solver = RandomSearch(problem, budget, seed)
    else:
        raise ValueError(algo)
    best = solver.run()
    trace = [(e, -f) for e, f in solver.trace]            # back to cost (lower is better)
    return best.genome, problem.score(best.genome), trace


def evals_to_target(trace, target_cost) -> int:
    for e, c in trace:
        if c <= target_cost:
            return e
    return -1


def curve_on_grid(trace, grid) -> np.ndarray:
    """Best cost so far at each grid point (step function from the improvement trace)."""
    out = np.empty(len(grid))
    j, cur = 0, np.nan
    for k, g in enumerate(grid):
        while j < len(trace) and trace[j][0] <= g:
            cur = trace[j][1]; j += 1
        out[k] = cur
    return out


def summarise(values: List[float]) -> Dict[str, float]:
    return {"best": min(values), "worst": max(values), "mean": statistics.mean(values),
            "median": statistics.median(values),
            "std": statistics.stdev(values) if len(values) > 1 else 0.0}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", nargs="+", default=["NL4", "NL6", "CIRC6"])
    ap.add_argument("--algorithms", nargs="+", default=ALGORITHMS)
    ap.add_argument("--runs", type=int, default=30)
    ap.add_argument("--budget", type=int, default=20000, help="fitness evaluations per run")
    ap.add_argument("--seed", type=int, default=1000, help="run i uses seed + i")
    ap.add_argument("--max-streak", type=int, default=3)
    ap.add_argument("--tag", default="pilot")
    args = ap.parse_args(argv)

    out = Path("results") / args.tag
    out.mkdir(parents=True, exist_ok=True)
    (out / "settings.json").write_text(json.dumps(vars(args), indent=2))

    run_rows, summary_rows, stats_lines = [], [], ["# Wilcoxon rank-sum tests (final cost, GA vs other)\n"]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for name in args.instances:
        inst = TTPInstance.load(name)
        grid = np.unique(np.linspace(1, args.budget, 200).astype(int))
        finals: Dict[str, List[float]] = {}
        fig, ax = plt.subplots(figsize=(8, 5))
        for algo in args.algorithms:
            t0 = time.time()
            costs, curves = [], []
            for i in range(args.runs):
                seed = args.seed + i
                genome, sc, trace = run_one(algo, inst, args.budget, seed, args.max_streak)
                costs.append(sc["cost"])
                curves.append(curve_on_grid(trace, grid))
                run_rows.append({"instance": name, "algorithm": algo, "seed": seed, "cost": sc["cost"],
                                 "distance": sc["distance"], "atmost": sc["atmost"], "norepeat": sc["norepeat"],
                                 "feasible": sc["feasible"],
                                 "evals_to_best_known": evals_to_target(trace, inst.best_known) if inst.best_known else "",
                                 "genome": repr(genome)})
            finals[algo] = costs
            feas = [r["feasible"] for r in run_rows if r["instance"] == name and r["algorithm"] == algo]
            s = summarise(costs)
            gap = (s["mean"] - inst.best_known) / inst.best_known * 100 if inst.best_known else float("nan")
            hits = sum(1 for c in costs if inst.best_known is not None and c <= inst.best_known)
            summary_rows.append({"instance": name, "algorithm": algo, **{k: round(v, 1) for k, v in s.items()},
                                 "feasible_rate": f"{sum(feas)}/{len(feas)}", "best_known": inst.best_known,
                                 "mean_gap_%": round(gap, 2), "hit_best_known": f"{hits}/{len(costs)}",
                                 "seconds": round(time.time() - t0, 1)})
            print(f"{name:7s} {algo:12s} best {s['best']:9.0f}  median {s['median']:9.0f}  "
                  f"feasible {sum(feas):2d}/{len(feas)}  ({time.time() - t0:.1f}s)")
            C = np.array(curves)
            med = np.nanmedian(C, axis=0)
            ax.plot(grid, med, label=algo)
            ax.fill_between(grid, np.nanpercentile(C, 25, axis=0), np.nanpercentile(C, 75, axis=0), alpha=0.2)
        if inst.best_known:
            ax.axhline(inst.best_known, color="black", linestyle="--", linewidth=1, label="best known")
        ax.set_xlabel("fitness evaluations"); ax.set_ylabel("best cost so far (distance + penalty)")
        ax.set_title(f"{name}: median of {args.runs} runs, 25-75% band")
        ax.set_yscale("log"); ax.legend(); fig.tight_layout()
        fig.savefig(out / f"convergence_{name}.png", dpi=150); plt.close(fig)

        if "GA" in finals:
            for algo, costs in finals.items():
                if algo == "GA":
                    continue
                stat, p = ranksums(finals["GA"], costs)
                m_ga, m_other = statistics.median(finals["GA"]), statistics.median(costs)
                better = "GA median lower" if m_ga < m_other else ("medians equal" if m_ga == m_other else "GA median higher")
                stats_lines.append(f"- {name}: GA vs {algo}: statistic = {stat:.3f}, p = {p:.3g} ({better})")

    with open(out / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(run_rows[0])); w.writeheader(); w.writerows(run_rows)
    with open(out / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0])); w.writeheader(); w.writerows(summary_rows)
    cols = list(summary_rows[0])
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in summary_rows]
    (out / "summary.md").write_text("\n".join(md) + "\n")
    (out / "stats.md").write_text("\n".join(stats_lines) + "\n")
    print(f"\nWrote results to {out}/")


if __name__ == "__main__":
    main()
