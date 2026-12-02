# experiment runner: repeated seeded runs of the GA and baselines on TTP instances
"""
Usage (from the repo root):
    python -m GeneticAlgorithm.experiments --instances NL4 NL6 CIRC6 --runs 30 --budget 20000 --tag pilot
    python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --set mutation_rate=0.5 \\
        --label mut0.5 --tag sensitivity
    python -m GeneticAlgorithm.experiments --tag pilot --analyse-only

For every instance and algorithm, run i uses seed = base_seed + i, so any single
run can be reproduced. Runs are spread over --workers processes and each result is
appended to results/<tag>/runs.csv as soon as it finishes; runs already in that file
are skipped, so an interrupted batch can simply be started again.

--set key=value changes one setting for this batch (repeatable):
    GA settings      population_size, crossover_rate, mutation_rate, tournament_size, local_search_steps
    TTP settings     penalty_weight (absolute), penalty_mult (x longest distance; default 4), repair_tries
--label names the variant: its results are reported as e.g. "GA[mut0.5]".

Writes to results/<tag>/:
    runs.csv      one row per run: final penalised cost, best feasible distance, breaks,
                  evaluations to best-known, seed, settings and the best feasible genome
    traces.csv    improvement points per run (best cost and best feasible distance vs evaluations)
    summary, stats and figures from GeneticAlgorithm.analysis
"""
import argparse
import csv
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

from .analysis import analyse
from .baselines import HillClimber, RandomSearch
from .config import Config
from .cycle import SteadyStateGA
from .problems.ttp import TTP, TTPInstance
from .tracking import FeasibleTracker

ALGORITHMS = ["GA", "GA-noX", "GA-repair", "HillClimber", "RandomSearch"]
ALL_ALGORITHMS = ALGORITHMS + ["GA-memetic"]
GA_KEYS = {"population_size", "crossover_rate", "mutation_rate", "tournament_size", "local_search_steps"}
TTP_KEYS = {"penalty_weight", "penalty_mult", "repair_tries"}

RUN_FIELDS = ["instance", "algorithm", "config", "seed", "budget", "max_streak", "settings",
              "cost", "distance", "atmost", "norepeat", "feasible", "best_feasible_distance",
              "evals_to_best_known", "evaluations", "best_known", "seconds", "genome"]
TRACE_FIELDS = ["instance", "config", "seed", "kind", "evaluations", "value"]


def ga_config(budget: int, seed: int, **overrides) -> Config:
    cfg = dict(population_size=100, crossover_rate=0.9, mutation_rate=1.0, tournament_size=3,
               max_evaluations=budget, seed=seed, verbose=False)
    cfg.update(overrides)
    return Config(**cfg)


def make_problem(instance: TTPInstance, max_streak: int, repair: bool, settings: dict) -> TTP:
    kwargs = {k: settings[k] for k in ("penalty_weight", "repair_tries") if k in settings}
    if "penalty_mult" in settings:
        kwargs["penalty_weight"] = settings["penalty_mult"] * max(max(row) for row in instance.D)
    return TTP(instance, max_streak=max_streak, repair=repair, **kwargs)


def run_one(job: dict):
    """Run one algorithm once (in a worker process); return the runs.csv row and trace rows."""
    algo, settings = job["algorithm"], job["settings"]
    instance = TTPInstance.load(job["instance"])
    tracker = FeasibleTracker(make_problem(instance, job["max_streak"], algo == "GA-repair", settings))
    t0 = time.time()
    if algo.startswith("GA"):
        overrides = {k: v for k, v in settings.items() if k in GA_KEYS}
        if algo == "GA-noX":
            overrides["crossover_rate"] = 0.0
        if algo == "GA-memetic":
            overrides.setdefault("local_search_steps", 5)
        solver = SteadyStateGA(tracker, ga_config(job["budget"], job["seed"], **overrides))
    elif algo == "HillClimber":
        solver = HillClimber(tracker, job["budget"], job["seed"])
    elif algo == "RandomSearch":
        solver = RandomSearch(tracker, job["budget"], job["seed"])
    else:
        raise ValueError(algo)
    best = solver.run()
    seconds = time.time() - t0

    sc = tracker.problem.score(best.genome)
    shown = tracker.best_feasible_genome or best.genome
    key = {k: job[k] for k in ("instance", "config", "seed")}
    row = {**key, "algorithm": algo, "budget": job["budget"], "max_streak": job["max_streak"],
           "settings": json.dumps(settings, sort_keys=True), "cost": sc["cost"], "distance": sc["distance"],
           "atmost": sc["atmost"], "norepeat": sc["norepeat"], "feasible": sc["feasible"],
           "best_feasible_distance": "" if tracker.best_feasible is None else tracker.best_feasible,
           "evals_to_best_known": "" if tracker.evals_to_best_known is None else tracker.evals_to_best_known,
           "evaluations": tracker.evaluations, "best_known": instance.best_known or "",
           "seconds": round(seconds, 2), "genome": repr(shown)}
    traces = [{**key, "kind": "cost", "evaluations": e, "value": -f} for e, f in solver.trace]
    traces += [{**key, "kind": "feasible", "evaluations": e, "value": d} for e, d in tracker.trace]
    return row, traces


def parse_settings(pairs):
    settings = {}
    for pair in pairs or []:
        key, _, value = pair.partition("=")
        if key not in GA_KEYS | TTP_KEYS:
            raise SystemExit(f"unknown setting '{key}'; choose from {sorted(GA_KEYS | TTP_KEYS)}")
        settings[key] = float(value) if "." in value else int(value)
    return settings


def finished_runs(path: Path):
    if not path.exists():
        return set()
    with open(path, newline="") as f:
        return {(r["instance"], r["config"], int(r["seed"]), int(r["budget"]), int(r["max_streak"]))
                for r in csv.DictReader(f)}


def append(path: Path, fields, rows):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", nargs="+", default=["NL4", "NL6", "CIRC6"])
    ap.add_argument("--algorithms", nargs="+", default=ALGORITHMS, choices=ALL_ALGORITHMS)
    ap.add_argument("--runs", type=int, default=30)
    ap.add_argument("--budget", type=int, default=20000, help="fitness evaluations per run")
    ap.add_argument("--budget-per-team", type=int, help="budget = this x number of teams (overrides --budget)")
    ap.add_argument("--seed", type=int, default=1000, help="run i uses seed + i")
    ap.add_argument("--max-streak", type=int, default=3)
    ap.add_argument("--set", dest="settings", action="append", metavar="KEY=VALUE", help="change one setting")
    ap.add_argument("--label", help="name for this variant, e.g. mut0.5 -> GA[mut0.5]")
    ap.add_argument("--tag", default="pilot", help="results go to results/<tag>/")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--analyse-only", action="store_true", help="skip running; redo tables and figures")
    args = ap.parse_args(argv)

    out = Path("results") / args.tag
    out.mkdir(parents=True, exist_ok=True)
    if not args.analyse_only:
        settings = parse_settings(args.settings)
        label = args.label or ("" if not settings else ",".join(f"{k}={v}" for k, v in settings.items()))
        if args.max_streak != 3:
            label = ",".join(filter(None, [label, f"atmost={args.max_streak}"]))
        with open(out / "settings.jsonl", "a") as f:     # one line per batch started in this folder
            f.write(json.dumps({**vars(args), "parsed_settings": settings}) + "\n")

        done = finished_runs(out / "runs.csv")
        jobs = []
        for name in args.instances:
            n = TTPInstance.load(name).n
            budget = args.budget_per_team * n if args.budget_per_team else args.budget
            for algo in args.algorithms:
                config = f"{algo}[{label}]" if label else algo
                for i in range(args.runs):
                    seed = args.seed + i
                    if (name, config, seed, budget, args.max_streak) not in done:
                        jobs.append({"instance": name, "algorithm": algo, "config": config, "seed": seed,
                                     "budget": budget, "max_streak": args.max_streak, "settings": settings})
        print(f"{len(jobs)} runs to do ({len(done)} already in {out / 'runs.csv'}), {args.workers} workers")

        with Pool(args.workers) as pool:
            for k, (row, traces) in enumerate(pool.imap_unordered(run_one, jobs), 1):
                append(out / "runs.csv", RUN_FIELDS, [row])        # written as each run finishes
                append(out / "traces.csv", TRACE_FIELDS, traces)
                print(f"[{k}/{len(jobs)}] {row['instance']:6s} {row['config']:16s} seed {row['seed']}: "
                      f"best feasible {row['best_feasible_distance'] or 'none'} ({row['seconds']}s)")

    analyse(out)


if __name__ == "__main__":
    main()
