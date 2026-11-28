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
Python 3.11, NumPy, SciPy and matplotlib. No EA frameworks are used.

### Run
From the repo root:

```
python -m GeneticAlgorithm.main                     # OneMax demo + one GA run on NL6, prints the fixture list
python -m unittest discover -s GeneticAlgorithm/tests -t .
python -m GeneticAlgorithm.experiments --instances NL4 NL6 NL8 CIRC6 CIRC8 --runs 30 --budget 20000 --tag pilot
```

The experiment runner runs the GA, the GA without crossover (`GA-noX`), the GA with repair
(`GA-repair`), a hill climber and random search, each 30 times with seeds `1000 + i`, and
writes `results/<tag>/`: per-run results (`runs.csv`), summary statistics (`summary.md`),
Wilcoxon rank-sum tests (`stats.md`) and convergence plots. `GA-memetic` can be added with
`--algorithms`.

### Code layout
- `GeneticAlgorithm/cycle.py`: the steady-state GA loop (tournament selection, negative-tournament replacement, evaluation budget)
- `GeneticAlgorithm/problems/ttp.py`: TTP instances, circle-method template, genome, decoder, cost, operators, repair
- `GeneticAlgorithm/problems/instances/`: NL4-NL10 distance matrices (CIRC instances are generated)
- `GeneticAlgorithm/baselines.py`: random search and hill climber
- `GeneticAlgorithm/experiments.py`: repeated runs, statistics and plots

### Data
NL distance matrices and best-known values are from the RobinX travel repository
(https://www.robinxval.ugent.be/RobinX/travelRepo.php), the successor to Michael Trick's
TTP benchmark site; instances defined by Easton, Nemhauser & Trick (2001).
