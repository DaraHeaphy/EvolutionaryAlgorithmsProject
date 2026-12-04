# EvolutionaryAlgorithmsProject
Repo for our Evolutionary Algorithms Project for module CS6524.

## Sports fixtures GA (Travelling Tournament Problem)

A steady-state genetic algorithm for the Travelling Tournament Problem (TTP): build a
double round-robin fixture list that minimises total team travel, with at most 3
consecutive home/away games and no back-to-back rematches.

Each genome fills in a fixed circle-method template (a team permutation, a round
order and one home/away bit per game), so every genome decodes to a valid double
round robin. Only the AtMost and NoRepeat rules can be broken, and these are handled
by a penalty (default) or a greedy repair.

### Requirements
Python 3.13 (results produced with 3.13.1), NumPy, SciPy and matplotlib; exact versions in `requirements.txt` (`pip install -r requirements.txt`). No EA frameworks are used.

### Run
From the repo root:

```
python -m GeneticAlgorithm.main                     # OneMax demo + one GA run on NL6, prints the fixture list
python -m unittest discover -s GeneticAlgorithm/tests -t .
python -m GeneticAlgorithm.experiments --instances NL4 NL6 NL8 CIRC6 CIRC8 --runs 30 --budget 20000 --tag pilot
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --set mutation_rate=0.5 --label mut0.5 --tag sensitivity
python -m GeneticAlgorithm.experiments --tag pilot --analyse-only      # redo tables and figures only
```

The experiment runner runs the GA, the GA without crossover (`GA-noX`), the GA with repair
(`GA-repair`), a hill climber and random search, each 30 times with seeds `1000 + i`.
`GA-memetic` can be added with `--algorithms`. Runs are spread over `--workers` processes
(default: all cores but one) and each result is saved as soon as it finishes; runs already
in `results/<tag>/runs.csv` are skipped, so an interrupted batch can be restarted with the
same command.

Options for the sensitivity study and other variants:
- `--set key=value` changes one setting (repeatable): `population_size`, `crossover_rate`,
  `mutation_rate`, `tournament_size`, `local_search_steps`, `penalty_weight`,
  `penalty_mult` (multiple of the longest distance; default 4) or `repair_tries`.
- `--label name` reports the variant as e.g. `GA[mut0.5]`.
- `--max-streak k` changes the AtMost limit; `--budget-per-team b` sets the budget to b x n.

### Reading the results
Everything for one batch is in `results/<tag>/`:
- `runs.csv`: one row per run, with its seed, settings, final penalised cost, best
  feasible distance (the best schedule that breaks no rules), evaluations to reach the
  best-known value, run time and the best feasible genome.
- `summary.md`: per instance and configuration, the feasibility rate, best / worst / mean /
  median / standard deviation of the best feasible distance, gap to best-known, and how
  often and how quickly the best-known value was reached.
- `stats.md`: two-sided Wilcoxon rank-sum tests of `GA` against every other configuration,
  Holm-corrected for the number of tests; a run with no feasible schedule ranks last.
- `convergence_<instance>.png` (median best feasible distance vs evaluations, 25-75% band,
  best-known dashed) and `box_<instance>.png` (final results over the runs).

All distances are minimised: lower is better.

### Code layout
- `GeneticAlgorithm/cycle.py`: the steady-state GA loop (tournament selection, negative-tournament replacement, evaluation budget)
- `GeneticAlgorithm/problems/ttp.py`: TTP instances, circle-method template, genome, decoder, cost, operators, repair
- `GeneticAlgorithm/problems/instances/`: NL4-NL10 distance matrices (CIRC instances are generated)
- `GeneticAlgorithm/baselines.py`: random search and hill climber
- `GeneticAlgorithm/experiments.py`: repeated, parallel, resumable runs
- `GeneticAlgorithm/tracking.py`: records the best feasible schedule during a run
- `GeneticAlgorithm/analysis.py`: summary statistics, Holm-corrected Wilcoxon tests, figures

### Data
NL distance matrices and best-known values are from the RobinX travel repository
(https://www.robinxval.ugent.be/RobinX/travelRepo.php), the successor to Michael Trick's
TTP benchmark site; instances defined by Easton, Nemhauser & Trick (2001).

### Documentation
- [Design document](docs/design.md): architecture, representation, fitness, operators, parameters, links to the literature, changes from Assignment 01, and the AI usage declaration (Appendix A)
- [Test report](docs/test_report.md): related work, benchmarks, unit tests, results, statistical tests, sensitivity study, comparison with the literature and limitations
- Results behind the report: `results/main`, `results/sensitivity`, `results/atmost2`, `results/full_budget`
