# Summary statistics, significance tests and figures for one results folder.
"""
Usage (from the repo root):
    python -m GeneticAlgorithm.analysis results/pilot

Reads runs.csv and traces.csv written by experiments.py and (re)writes:
    summary.csv / summary.md   per instance and configuration: feasibility rate; best, worst,
                               mean, median and std of the best FEASIBLE distance; gap to
                               best-known; how often and how fast the best-known was reached
    stats.csv / stats.md       Wilcoxon rank-sum tests of the reference configuration (GA)
                               against every other configuration, Holm-corrected
    convergence_<inst>.png     median best feasible distance vs evaluations, 25-75% band
    box_<inst>.png             final best feasible distance over the runs
A run that never found a feasible schedule ranks last in the tests (distance = +inf)
and is left out of the distance statistics; the feasibility rate reports how many.
"""
import csv
import math
import statistics
import sys
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

import numpy as np
from scipy.stats import ranksums

ALPHA = 0.05
REFERENCE = "GA"


def _num(x):
    return None if x in ("", None) else float(x)


def _read(path: Path) -> List[dict]:
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def holm(pvalues: List[float]) -> List[float]:
    """Holm-Bonferroni adjusted p-values: controls false positives across many tests."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [1.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def final_distances(rows: List[dict]) -> List[float]:
    return [_num(r["best_feasible_distance"]) if r["best_feasible_distance"] != "" else math.inf for r in rows]


def summarise(rows: List[dict]) -> dict:
    feas = [_num(r["best_feasible_distance"]) for r in rows if r["best_feasible_distance"] != ""]
    best_known = _num(rows[0]["best_known"])
    gaps = [100 * (d - best_known) / best_known for d in feas] if best_known else []
    hits = [_num(r["evals_to_best_known"]) for r in rows if r["evals_to_best_known"] != ""]

    def r1(x):
        return None if x is None else round(x, 1)

    return {
        "runs": len(rows),
        "feasible_%": r1(100 * len(feas) / len(rows)),
        "best": min(feas) if feas else None,
        "worst": max(feas) if feas else None,
        "mean": r1(statistics.mean(feas)) if feas else None,
        "median": statistics.median(feas) if feas else None,
        "std": r1(statistics.stdev(feas)) if len(feas) > 1 else None,
        "best_known": best_known,
        "mean_gap_%": round(statistics.mean(gaps), 2) if gaps else None,
        "median_gap_%": round(statistics.median(gaps), 2) if gaps else None,
        "hit_best_known": f"{len(hits)}/{len(rows)}" if best_known else None,
        "median_evals_to_best_known": statistics.median(hits) if hits else None,
        "mean_seconds": r1(statistics.mean(_num(r["seconds"]) for r in rows)),
    }


def reference_config(inst: str, groups) -> str:
    """The plain GA for this instance: "GA" if present, otherwise the GA variant of a
    labelled batch such as "GA[atmost=2]" (shortest GA config name)."""
    if (inst, REFERENCE) in groups:
        return REFERENCE
    ga = sorted((c for i, c in groups if i == inst and groups[i, c][0]["algorithm"] == "GA"), key=len)
    return ga[0] if ga else None


def significance(groups: Dict[tuple, List[dict]]) -> List[dict]:
    tests = []
    for inst in sorted({i for i, _ in groups}):
        reference = reference_config(inst, groups)
        if reference is None:
            continue
        ref = final_distances(groups[inst, reference])
        for (i, config), rows in sorted(groups.items()):
            if i != inst or config == reference:
                continue
            other = final_distances(rows)
            if len(set(ref + other)) == 1:
                stat, p = 0.0, 1.0                 # identical results: nothing to test
            else:
                stat, p = ranksums(ref, other)
            tests.append({"instance": inst, "A": reference, "B": config,
                          "median_A": statistics.median(ref), "median_B": statistics.median(other),
                          "statistic": round(float(stat), 3), "p": float(p)})
    for t, p_adj in zip(tests, holm([t["p"] for t in tests])):
        t["p_holm"] = p_adj
        if p_adj >= ALPHA:
            t["verdict"] = "no significant difference"
        else:
            # Direction from the rank-sum statistic (negative = A's results rank lower = better),
            # not from the medians, which can be equal when one side has a worse tail.
            t["verdict"] = f"{t['A']} better" if t["statistic"] < 0 else f"{t['B']} better"
        t["p"], t["p_holm"] = f"{t['p']:.3g}", f"{p_adj:.3g}"
    return tests


def step_curve(points, grid) -> np.ndarray:
    """Best-so-far at each grid point; NaN before the first feasible schedule."""
    points = sorted(points)
    out, j, cur = np.full(len(grid), np.nan), 0, np.nan
    for k, g in enumerate(grid):
        while j < len(points) and points[j][0] <= g:
            cur = points[j][1]
            j += 1
        out[k] = cur
    return out


def plots(out: Path, groups, traces):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    by_run = defaultdict(list)
    for t in traces:
        if t["kind"] == "feasible":
            by_run[(t["instance"], t["config"], t["seed"])].append((int(t["evaluations"]), float(t["value"])))

    for inst in sorted({i for i, _ in groups}):
        configs = sorted(c for i, c in groups if i == inst)
        budget = max(int(r["budget"]) for c in configs for r in groups[inst, c])
        grid = np.unique(np.linspace(1, budget, 300).astype(int))
        best_known = _num(groups[inst, configs[0]][0]["best_known"])

        fig, ax = plt.subplots(figsize=(8, 5))
        for c in configs:
            curves = [step_curve(by_run[(inst, c, r["seed"])], grid) for r in groups[inst, c]]
            C = np.array(curves)
            with warnings.catch_warnings():
                # Early grid points where no run is feasible yet give an all-NaN median: expected
                warnings.simplefilter("ignore", RuntimeWarning)
                ax.plot(grid, np.nanmedian(C, axis=0), label=c)
                ax.fill_between(grid, np.nanpercentile(C, 25, axis=0), np.nanpercentile(C, 75, axis=0), alpha=0.15)
        if best_known:
            ax.axhline(best_known, color="black", linestyle="--", linewidth=1, label="best known")
        ax.set(xlabel="fitness evaluations", ylabel="best feasible distance so far",
               title=f"{inst}: median over runs, 25-75% band")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / f"convergence_{inst}.png", dpi=150)
        plt.close(fig)

        data = [[d for d in final_distances(groups[inst, c]) if math.isfinite(d)] for c in configs]
        fig, ax = plt.subplots(figsize=(1.3 * len(configs) + 2, 4.5))
        ax.boxplot(data)
        ax.set_xticks(range(1, len(configs) + 1), configs, rotation=30, ha="right", fontsize=8)
        if best_known:
            ax.axhline(best_known, color="black", linestyle="--", linewidth=1)
        ax.set(ylabel="final best feasible distance", title=f"{inst}: final results over runs")
        fig.tight_layout()
        fig.savefig(out / f"box_{inst}.png", dpi=150)
        plt.close(fig)


def _write_csv(path: Path, rows: List[dict]):
    if rows:
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def _markdown(rows: List[dict]) -> str:
    if not rows:
        return "(none)\n"
    cols = list(rows[0])
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join("" if r[c] is None else str(r[c]) for c in cols) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def analyse(out: Path) -> None:
    out = Path(out)
    runs = _read(out / "runs.csv")
    if not runs:
        print(f"no runs in {out}")
        return
    groups = defaultdict(list)
    for r in runs:
        groups[(r["instance"], r["config"])].append(r)

    summary = [{"instance": i, "config": c, **summarise(rows)} for (i, c), rows in sorted(groups.items())]
    tests = significance(groups)
    _write_csv(out / "summary.csv", summary)
    (out / "summary.md").write_text(_markdown(summary))
    _write_csv(out / "stats.csv", tests)
    (out / "stats.md").write_text(
        "# Wilcoxon rank-sum tests on final best feasible distance (plain GA vs others)\n\n"
        f"Two-sided, Holm-corrected across all {len(tests)} tests; verdict at alpha = {ALPHA}. "
        "Runs with no feasible schedule rank last.\n\n" + _markdown(tests))
    plots(out, groups, _read(out / "traces.csv"))
    print(f"analysis written to {out}/ ({len(summary)} configurations, {len(tests)} tests)")


if __name__ == "__main__":
    analyse(Path(sys.argv[1] if len(sys.argv) > 1 else "results/pilot"))
