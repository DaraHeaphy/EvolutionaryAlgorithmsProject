# Test Report: A Genetic Algorithm for the Travelling Tournament Problem

CS6524 Evolutionary Algorithms, Assignment 02. Dara Heaphy (23369914) and Patrick Walsh (23372176).

## 1. Summary

We tested a steady-state GA whose circle-method encoding makes every genome a valid
double round robin. Over 30 seeded runs per configuration on eight benchmark instances
(four NL, three CIRC and our own League of Ireland instance):

- **The GA beats random search on every instance except NL4** (where every method finds the
  optimum) and **beats a hill climber on seven of eight instances**, all significant after
  Holm correction.
- **Crossover made no significant difference on any instance.** The GA with crossover switched
  off performed the same as the full GA. The population helps; recombination, as implemented
  here, does not. This partly supports Verduin et al.'s (2023) claim that the TTP is "too
  constrained for genetic algorithms", even when the encoding guarantees valid children.
- **Penalty vs repair:** repair is significantly better on NL10 and the League of Ireland instance
  and no different elsewhere; it costs 3 to 11 times more run time, and its repair attempts are not
  charged to the budget.
- **Every GA variant ended with a feasible schedule in 100% of runs**, and with the tighter
  AtMost = 2 limit the GA still did, while random search and the hill climber often failed.
- **Sensitivity (NL8):** reducing the mutation rate makes results significantly worse; the
  penalty weight (1x to 16x) and population size (50 to 200) make no significant difference.
- **The gap to the best-known values grows with instance size:** 0% on NL4, 3% on NL6, 14% on NL8,
  20% on NL10 (median GA results at 5,000 x n evaluations). **Doubling the budget did not reduce
  it:** runs stop improving after about a fifth of the budget, so the gap reflects premature
  convergence and/or the reach of the encoding, not too few evaluations.

## 2. Related work: benchmarks, measures and results

- **Easton, Nemhauser & Trick (2001)**
  - Method: Problem definition; exact and heuristic approaches
  - Benchmarks: Defined the NL instances (real US National League distances)
  - What they report: Total distance; the instances became the standard test set
- **Anagnostopoulos et al. (2006), TTSA**
  - Method: Simulated annealing; the round robin is a hard constraint and AtMost / NoRepeat are penalised soft constraints; five move types including partial swaps; adaptive penalty (strategic oscillation) and reheats
  - Benchmarks: NL8 to NL16 (NL6 left out because TTSA always solves it)
  - What they report: Best, worst, mean and standard deviation of distance over 50 runs, and CPU time; improved every best-known value for 10 or more teams at the time
- **Biajoli & Lorena (2006)**
  - Method: GA + simulated annealing; population seeded by the polygon (circle) method
  - Benchmarks: Mirrored TTP instances
  - What they report: Total distance against earlier methods
- **Khelifa, Boughaci & Aimeur (2020)**
  - Method: Constructive start by graph matching, GA with a problem-specific crossover, round-ordering heuristic
  - Benchmarks: NL instances, TTP and unconstrained TTP
  - What they report: Total distance compared with state-of-the-art methods
- **Verduin, Thomson & van den Berg (2023)**
  - Method: Analysis of random sampling of TTP schedules
  - Benchmarks: Standard TTP formulation
  - What they report: Probability that a random schedule is feasible; argue GAs struggle on the TTP
- **Van Bulck et al. (2020), RobinX; Van Bulck & Goossens (2023), ITC2021**
  - Method: Data format and repository; timetabling competition
  - Benchmarks: RobinX maintains the NL and CIRC best-known values (successor to Trick's site); ITC2021 instances
  - What they report: Best-known values and bounds; competition winners used simulated annealing and local search

**How this shaped our test design.**

- **Benchmarks:** NL is the established external benchmark with published best-known values,
  so it lets us measure a gap. CIRC uses the same rules with a completely different, synthetic
  distance structure (teams on a circle). Both have best-known values on RobinX.
- **Measures:** the TTP literature reports total distance per instance, usually the best and
  often the mean over runs, plus run time. We report the same, plus the gap to best-known,
  feasibility rate, convergence curves, and Wilcoxon rank-sum tests, which the TTP papers above
  rarely include and the assignment requires.
- **Baselines and ablations:** Verduin et al.'s critique makes the crossover ablation the key
  test; TTSA's success with penalised infeasible search motivates penalty vs repair.

## 3. Benchmark problems

- **NL**
  - Instances: NL4, NL6, NL8, NL10
  - Teams (n): 4 to 10
  - Character: Real, irregular US city distances
  - Best-known source: RobinX (accessed 27 Nov 2026)
- **CIRC**
  - Instances: CIRC6, CIRC8, CIRC10
  - Teams (n): 6 to 10
  - Character: Synthetic: distance = steps around a circle; regular, many ties
  - Best-known source: RobinX (accessed 27 Nov 2026)
- **League of Ireland**
  - Instances: LOI10
  - Teams (n): 10
  - Character: Our own instance: real road distances between the grounds of the 10 clubs in the 2026 League of Ireland Premier Division; four Dublin clubs 3 to 30 km apart, the rest 35 to 400 km
  - Best-known source: None: no published results; compared against the baselines
- **AtMost = 2**
  - Instances: NL6, NL8, CIRC8 with at most 2 consecutive home/away games
  - Teams (n): 6 to 8
  - Character: Tighter constraints: a smaller feasible space
  - Best-known source: None for this variant (standard values are lower bounds)

The genome grows from 16 genes (NL4) to 73 genes (NL10, CIRC10 and LOI10), so the sets differ in
dimensionality, distance structure and constraint tightness.

- **Best-known distance**
  - NL4: 8,276
  - NL6: 23,916
  - NL8: 39,721
  - NL10: 59,436
  - CIRC6: 64
  - CIRC8: 132
  - CIRC10: 242
  - LOI10: none
- **Evaluation budget (5,000 x n)**
  - NL4: 20,000
  - NL6: 30,000
  - NL8: 40,000
  - NL10: 50,000
  - CIRC6: 30,000
  - CIRC8: 40,000
  - CIRC10: 50,000
  - LOI10: 50,000

**League of Ireland instance (LOI10).** Teams, in matrix order: Bohemians (Dalymount Park),
Derry City (Ryan McBride Brandywell Stadium), Drogheda United (Sullivan and Lambe Park), Dundalk
(Oriel Park), Galway United (Eamonn Deacy Park), Shamrock Rovers (Tallaght Stadium), Shelbourne
(Tolka Park), Sligo Rovers (The Showgrounds), St Patrick's Athletic (Richmond Park), Waterford
(RSC). Clubs and grounds from the 2026 season's Wikipedia page; distances are the fastest
driving route between grounds in whole kilometres, from Google Maps (accessed 1 December 2026). Driving
distances need not satisfy the triangle inequality: for example, the fastest Tallaght Stadium to
Tolka Park route uses the M50 (30 km), longer than going via Dalymount Park (16 km). The file is
`GeneticAlgorithm/problems/instances/LOI10.txt`.

## 4. Experimental setup

- **Algorithms:** GA (crossover rate 0.9); GA-noX (crossover rate 0, the crossover ablation);
  GA-repair (greedy repair before scoring, the penalty vs repair ablation); hill climber and
  random search (baselines). All use the same genome, moves and evaluation budget.
- **GA settings:** population 100; tournament size 3 for parent selection and replacement;
  two children per step, each replacing the loser of a negative tournament if better;
  one mutation move per child (swap two teams, swap two rounds, or flip one venue);
  penalty weight 4 x the longest distance per broken rule.
- **Budget:** 5,000 x n fitness evaluations per run; a run stops early if it reaches the
  best-known value. Repair attempts are not counted as evaluations (see Section 8).
- **Runs and seeds:** 30 independent runs per configuration and instance; run i uses seed
  1000 + i. Every seed is stored in `results/<tag>/runs.csv`.
- **Result of a run:** the best *feasible* distance found at any point (zero AtMost and
  NoRepeat breaks). A run with no feasible schedule is reported in the feasibility rate and
  ranks last in the statistical tests.
- **Statistics:** best, worst, mean, median and standard deviation; feasibility rate; gap to
  best-known = (result - best-known) / best-known; number of runs reaching the best-known value
  and evaluations needed. Two-sided Wilcoxon rank-sum tests (Wilcoxon, 1945) of the GA against
  every other configuration, with the Holm (1979) correction across all tests in a batch, at
  alpha = 0.05. Non-parametric tests with a Holm correction are the approach recommended for
  comparing evolutionary algorithms by Derrac et al. (2011), because EA results rarely meet the
  normality assumption of a t-test. Derrac et al. pair algorithms across many benchmark functions
  (the signed-rank version); we compare 30 independent runs on one instance at a time, so we use the
  rank-sum version, which does not assume paired samples.
- **Environment:** Python 3.13.1, NumPy, SciPy and matplotlib (exact versions in `requirements.txt`);
  Windows laptop with a 13th Gen Intel Core i5, 15 worker processes. Run times in the tables are
  wall-clock seconds per run on this machine.

## 5. Correctness tests

30 unit tests (`python -m unittest discover -s GeneticAlgorithm/tests -t .`), all passing.

- **Circle-method template**: For n = 4 to 16: every position plays once per round; every pair meets exactly once
- **Decoder**: 200 random genomes on each of NL4, NL6, NL10, CIRC8 all decode to valid double round robins
- **Operators on TTP genomes**: Crossover and mutation always return valid genomes; genome length is n + 2(n-1) + n(n-1)/2
- **Distance**: The 4-team season on presentation slide 3 scores 11,110 on NL4, matching a hand calculation
- **Constraint counters**: That season breaks no rules; a run of 5 with limit 3 counts 2 AtMost breaks; a repeated pair counts one NoRepeat break per pair
- **CIRC distances**: Distance is the number of steps around the circle
- **Order crossover**: The worked example ([A B C D], [D C B A] gives [D B C A]); 500 random crossovers give permutations
- **Uniform, one-point, swap**: Children take genes from both parents; swap changes exactly two positions
- **Selection**: Tournament and negative tournament pick the best and worst; the worst can never win a 3-way tournament
- **Engine**: Same seed gives the same run; the evaluation budget is respected exactly (GA and both baselines)
- **Feasible tracker**: Scores exactly as the TTP fitness does; its best schedule is feasible; its trace never gets worse
- **End to end**: The GA reaches the NL4 best-known value; OneMax and knapsack still work

## 6. Results

Full tables: `results/main/summary.md`; tests: `results/main/stats.md`; figures:
`results/main/convergence_*.png` and `box_*.png`.

### 6.1 GA against the baselines

Median best feasible distance over 30 runs (gap to best-known in brackets).

- **NL4**
  - Best-known: 8,276
  - GA: 8,276 (0.0%)
  - Hill climber: 8,276 (0.0%)
  - Random search: 8,276 (0.0%)
  - GA vs hill climber (p, Holm): 0.034, GA better
  - GA vs random search (p, Holm): 1, no difference
- **NL6**
  - Best-known: 23,916
  - GA: 24,666 (3.1%)
  - Hill climber: 25,674 (7.4%)
  - Random search: 26,380 (10.3%)
  - GA vs hill climber (p, Holm): 1.8e-5, GA better
  - GA vs random search (p, Holm): 9.2e-10, GA better
- **NL8**
  - Best-known: 39,721
  - GA: 45,144 (13.7%)
  - Hill climber: 46,832 (17.9%)
  - Random search: 51,131 (28.7%)
  - GA vs hill climber (p, Holm): 1.1e-7, GA better
  - GA vs random search (p, Holm): 9.2e-10, GA better
- **NL10**
  - Best-known: 59,436
  - GA: 71,358 (20.1%)
  - Hill climber: 74,752 (25.8%)
  - Random search: 87,849 (47.8%)
  - GA vs hill climber (p, Holm): 1.4e-6, GA better
  - GA vs random search (p, Holm): 9.2e-10, GA better
- **CIRC6**
  - Best-known: 64
  - GA: 66 (3.1%)
  - Hill climber: 68 (6.2%)
  - Random search: 72 (12.5%)
  - GA vs hill climber (p, Holm): 0.36, no difference
  - GA vs random search (p, Holm): 2.5e-9, GA better
- **CIRC8**
  - Best-known: 132
  - GA: 155 (17.4%)
  - Hill climber: 158 (19.7%)
  - Random search: 184 (39.4%)
  - GA vs hill climber (p, Holm): 0.027, GA better
  - GA vs random search (p, Holm): 9.2e-10, GA better
- **CIRC10**
  - Best-known: 242
  - GA: 304 (25.6%)
  - Hill climber: 314 (29.8%)
  - Random search: 392 (62.0%)
  - GA vs hill climber (p, Holm): 0.025, GA better
  - GA vs random search (p, Holm): 9.2e-10, GA better
- **LOI10**
  - Best-known: none
  - GA: 18,205 km
  - Hill climber: 19,105 km
  - Random search: 22,539 km
  - GA vs hill climber (p, Holm): 1.6e-6, GA better
  - GA vs random search (p, Holm): 9.2e-10, GA better

On NL4 every GA run reached 8,276; the hill climber did in 16 of 30 runs. Random search also
reached it in every run: NL4 is small enough that it does not separate the methods.
Random search failed to find any feasible schedule in 1 of 30 runs on NL10, CIRC10 and LOI10;
every other configuration was feasible in all runs. On the League of Ireland instance the GA's
median season is 900 km (5%) shorter than the hill climber's and 4,300 km (19%) shorter than
random search's.

![NL8 convergence](../results/main/convergence_NL8.png)

### 6.2 Ablation 1: crossover on vs off

- **NL4**
  - GA median: 8,276
  - GA-noX median: 8,276
  - p (Holm): 1
  - Verdict: no significant difference
- **NL6**
  - GA median: 24,666
  - GA-noX median: 24,872
  - p (Holm): 0.33
  - Verdict: no significant difference
- **NL8**
  - GA median: 45,144
  - GA-noX median: 45,337
  - p (Holm): 1
  - Verdict: no significant difference
- **NL10**
  - GA median: 71,358
  - GA-noX median: 71,411
  - p (Holm): 1
  - Verdict: no significant difference
- **CIRC6**
  - GA median: 66
  - GA-noX median: 66
  - p (Holm): 1
  - Verdict: no significant difference
- **CIRC8**
  - GA median: 155
  - GA-noX median: 154
  - p (Holm): 1
  - Verdict: no significant difference
- **CIRC10**
  - GA median: 304
  - GA-noX median: 305
  - p (Holm): 1
  - Verdict: no significant difference
- **LOI10**
  - GA median: 18,205
  - GA-noX median: 18,097
  - p (Holm): 1
  - Verdict: no significant difference

Crossover did not help on any instance. On CIRC6 the mutation-only version reached the optimum
more often (7 of 30 runs against 2 of 30). Both versions beat the hill climber, so the
population and selection help, but recombination adds nothing measurable here.

**Why, in our view:** OX keeps the *relative order* of teams but shifts their *absolute
positions*, and in the circle-method encoding a team's position is what decides its fixtures,
so a child inherits little of what made a parent good. A good road trip also depends on the
team positions, round order and venue bits together; taking the parts from different parents
can split those combinations up.

### 6.3 Ablation 2: penalty vs repair

- **NL6**
  - GA (penalty) median: 24,666
  - GA-repair median: 24,553
  - p (Holm): 1
  - Mean run time, penalty / repair: 4.7 s / 15.1 s
- **NL8**
  - GA (penalty) median: 45,144
  - GA-repair median: 45,038
  - p (Holm): 1
  - Mean run time, penalty / repair: 8.7 s / 60.1 s
- **NL10**
  - GA (penalty) median: 71,358
  - GA-repair median: 70,156
  - p (Holm): 0.048, repair better
  - Mean run time, penalty / repair: 34.3 s / 171.0 s
- **CIRC6**
  - GA (penalty) median: 66
  - GA-repair median: 66
  - p (Holm): 0.066
  - Mean run time, penalty / repair: 9.9 s / 28.9 s
- **CIRC8**
  - GA (penalty) median: 155
  - GA-repair median: 156
  - p (Holm): 1
  - Mean run time, penalty / repair: 19.7 s / 140.0 s
- **CIRC10**
  - GA (penalty) median: 304
  - GA-repair median: 304
  - p (Holm): 1
  - Mean run time, penalty / repair: 14.5 s / 157.3 s
- **LOI10**
  - GA (penalty) median: 18,205
  - GA-repair median: 17,903
  - p (Holm): 0.025, repair better
  - Mean run time, penalty / repair: 14.1 s / 151.9 s

Repair is significantly better on NL10 and LOI10, the two largest real-distance instances, and has
a lower median on NL6 and NL8 without reaching significance. But up to 50 repair attempts per evaluation are not counted against the
budget, so repair gets extra search for free (Section 8), and it is 3 to 11 times slower. The
penalty version already reaches 100% feasibility, so repair's benefit is extra local search,
not feasibility.

### 6.4 Sensitivity study (NL8)

One parameter changed at a time from the default GA, 30 runs each, 40,000 evaluations
(`results/sensitivity/`). Each variant is tested against the default (Holm-corrected).

- **Default (mutation 1.0, penalty 4 x longest distance, population 100)**
  - Median: 45,144
  - Median gap: 13.7%
  - Std: 904
- **Mutation rate 0.5**
  - Median: 46,372
  - Median gap: 16.7%
  - Std: 830
  - p (Holm) vs default: 7.2e-6
  - Verdict: default better
- **Mutation rate 0.25**
  - Median: 46,671
  - Median gap: 17.5%
  - Std: 850
  - p (Holm) vs default: 4.8e-7
  - Verdict: default better
- **Penalty 1 x longest distance**
  - Median: 45,021
  - Median gap: 13.3%
  - Std: 679
  - p (Holm) vs default: 1
  - Verdict: no significant difference
- **Penalty 16 x longest distance**
  - Median: 45,016
  - Median gap: 13.3%
  - Std: 820
  - p (Holm) vs default: 1
  - Verdict: no significant difference
- **Population 50**
  - Median: 45,318
  - Median gap: 14.1%
  - Std: 786
  - p (Holm) vs default: 1
  - Verdict: no significant difference
- **Population 200**
  - Median: 44,924
  - Median gap: 13.1%
  - Std: 589
  - p (Holm) vs default: 1
  - Verdict: no significant difference

- **Mutation matters most.** Lowering the chance of a move per child from 1.0 to 0.5 or 0.25
  makes results significantly worse: with crossover adding little (Section 6.2), mutation is
  the GA's main source of improvement, so fewer moves means less search.
- **The penalty weight is robust** across a 16-fold range (1x to 16x the longest distance): every
  setting gave 100% feasible runs and the same results, so the default does not need fine tuning.
- **Population size** between 50 and 200 makes no significant difference; 200 has the lowest
  median and spread, which suggests a larger population may help slightly with more budget.
- **Reproducibility check:** the default GA in this batch reproduced the main batch exactly
  (same seeds, same budget, identical median 45,144 and standard deviation 904).

### 6.5 Tighter constraints: AtMost = 2

GA, GA-noX, hill climber and random search with at most 2 consecutive home or away games,
5,000 x n evaluations (`results/atmost2/`). Gaps are to the standard AtMost = 3 best-known values,
which are only lower bounds here, so they are not comparable with Section 6.1.

- **NL6**
  - Measure: Feasible runs
  - GA: 100%
  - GA-noX: 100%
  - Hill climber: 93%
  - Random search: 100%
- **NL6**
  - Measure: Median distance
  - GA: 28,189
  - GA-noX: 28,386
  - Hill climber: 29,075
  - Random search: 30,910
- **NL8**
  - Measure: Feasible runs
  - GA: 100%
  - GA-noX: 97%
  - Hill climber: 67%
  - Random search: 0%
- **NL8**
  - Measure: Median distance
  - GA: 52,116
  - GA-noX: 52,348
  - Hill climber: 53,302
  - Random search: none feasible
- **CIRC8**
  - Measure: Feasible runs
  - GA: 100%
  - GA-noX: 100%
  - Hill climber: 80%
  - Random search: 0%
- **CIRC8**
  - Measure: Median distance
  - GA: 184
  - GA-noX: 184
  - Hill climber: 188
  - Random search: none feasible

- **Feasibility separates the methods.** With the tighter limit, random search never found a
  feasible schedule on NL8 or CIRC8, and the hill climber failed in 7% to 33% of runs. The GA
  found a feasible schedule in every run on every instance.
- **The GA beats the hill climber and random search on all three instances** (p (Holm) from
  2.6e-10 to 0.024).
- **Crossover again makes no significant difference** (p (Holm) = 0.59 on all three).

### 6.6 Effect of a larger budget

GA, GA-noX and hill climber at 10,000 x n evaluations (double the main budget) on NL8, NL10, CIRC8
and CIRC10, same seeds (`results/full_budget/`).

- **NL8**
  - GA median, 5,000 x n: 45,144 (13.7%)
  - GA median, 10,000 x n: 45,043 (13.4%)
  - Hill climber, both budgets: 46,832 (17.9%)
  - GA vs hill climber at 10,000 x n (p, Holm): 3.2e-8, GA better
- **NL10**
  - GA median, 5,000 x n: 71,358 (20.1%)
  - GA median, 10,000 x n: 71,358 (20.1%)
  - Hill climber, both budgets: 74,752 (25.8%)
  - GA vs hill climber at 10,000 x n (p, Holm): 4.0e-7, GA better
- **CIRC8**
  - GA median, 5,000 x n: 155 (17.4%)
  - GA median, 10,000 x n: 154 (16.7%)
  - Hill climber, both budgets: 158 (19.7%)
  - GA vs hill climber at 10,000 x n (p, Holm): 0.0026, GA better
- **CIRC10**
  - GA median, 5,000 x n: 304 (25.6%)
  - GA median, 10,000 x n: 304 (25.6%)
  - Hill climber, both budgets: 314 (29.8%)
  - GA vs hill climber at 10,000 x n (p, Holm): 0.0054, GA better

**Doubling the budget barely changed anything.** Because the seeds are the same, a run with the
larger budget follows exactly the same path as before and then continues, so identical results
mean no further improvement was found. When the last improvement happened (median over 30 runs,
as a share of the 10,000 x n budget):

- **NL8**
  - GA: 11%
  - GA-noX: 8%
  - Hill climber: 1%
- **NL10**
  - GA: 19%
  - GA-noX: 12%
  - Hill climber: 1%
- **CIRC8**
  - GA: 15%
  - GA-noX: 11%
  - Hill climber: 1%
- **CIRC10**
  - GA: 18%
  - GA-noX: 12%
  - Hill climber: 2%

- **All three methods stagnate early.** The hill climber is stuck in a local optimum within the
  first 1-2% of its budget; the GA keeps improving for longer but stops after about a fifth.
- **Crossover keeps the GA improving for longer** (the GA's last improvement comes later than
  GA-noX's on every instance), even though the final results are not significantly different
  (Section 6.2).
- **The gap is therefore not a budget effect.** It comes from premature convergence of the
  population, from the reach of the circle-method encoding, or both. These experiments cannot
  fully separate the two; a diversity measure, restarts, or the direct encoding (future work) would.
- **NL6 points to an encoding ceiling.** On NL6 the best run of each GA variant (GA, GA-noX and
  GA-repair, 90 runs in all, `results/main/`) is exactly the same distance, 24,073, 0.66% above the
  best-known 23,916. Ten runs reached 24,073 independently (GA 6, GA-noX 2, GA-repair 2), and none
  went below it. Three variants with different operators and constraint handling stopping at
  the same value is what we would expect if 24,073 is the best schedule the circle-method family
  contains for NL6, and the optimum lies outside it. This is evidence, not proof: enumerating
  the family for NL6, or checking whether the published optimal NL6 schedule can be written as a
  circle-method schedule, would settle it.

## 7. Comparison with the literature

### Against TTSA (Anagnostopoulos et al., 2006)

- **NL8**
  - TTSA best / mean over 50 runs: 39,721 / 39,721 (every run optimal)
  - TTSA mean CPU time per run: 1,639 s
  - Our GA best / median over 30 runs: 43,014 / 45,144
  - Our GA mean time per run: 8.7 s
- **NL10**
  - TTSA best / mean over 50 runs: 59,583 / 59,606
  - TTSA mean CPU time per run: 40,269 s (about 11 hours)
  - Our GA best / median over 30 runs: 67,136 / 71,358
  - Our GA mean time per run: 34.3 s

TTSA's times are on a 1.5 GHz AMD Athlon from the early 2000s, ours on a modern laptop, so
time is only a rough guide, but the difference in effort is several orders of magnitude: TTSA
cools very slowly and is restarted repeatedly by reheats, while our runs stop at 40,000 to
50,000 evaluations. TTSA's NL10 best (59,583) has since been improved to the current best-known
59,436 (Langford, reported in their Table 9 and on RobinX).

**The comparison that matters most is about moves, not budget.** TTSA uses the same split as our
encoding: the double round robin is a hard constraint that every candidate satisfies, and AtMost
and NoRepeat are penalised. Its three simple moves (SwapHomes, SwapRounds, SwapTeams) are the
three moves our GA uses. The authors report that these three moves alone are not enough to
explore the whole search space and lead to suboptimal solutions on larger instances; they add
two partial-swap moves to make the search space better connected. This matches what we see in
Section 6.6: all our methods stop improving early, and the gap grows with instance size. Our
encoding cannot express the partial swaps, because they break the circle-method structure, so
our neighbourhood is the restricted one TTSA found insufficient. This gives a concrete,
literature-backed reason for our gap beyond the budget, and supports the direct encoding with
richer moves as future work.

TTSA also explores infeasible schedules with an adaptive penalty, where we use a fixed one. Our
sensitivity study (Section 6.4) found results insensitive to the fixed weight between 1x and 16x,
and every GA run ended feasible, so the penalty is not what limits us.

### Against Khelifa et al. (2020)

We could not access the full text of Khelifa et al. (2020), so we cannot compare numbers or
budgets directly; this is a limitation of our comparison. From the abstract, their method has
three parts: a constructive start that builds a low-travel schedule, a GA with a problem-specific
crossover, and a heuristic for ordering the rounds. They report results comparable to the state
of the art on the standard TTP and better on the unconstrained version. Our GA has none of these
problem-specific parts, and our crossover ablation found standard crossover adds nothing; their
reported success with a crossover designed for the TTP suggests that the operator, not the
population, is what made the difference in their GA.

### Against Verduin et al. (2023)

Our encoding removes their main objection (random schedules are almost never valid): every
individual is a valid round robin and every GA run ended feasible. But our crossover ablation
found no benefit from recombination on any of the eight instances, so our results agree with the
practical part of their claim: on the TTP, the population helps but standard crossover does not.

## 8. Limitations

- **Budget:** 5,000 x n evaluations is small compared with published runs (Section 7), although
  Section 6.6 shows more evaluations alone would not close the gap for this GA.
- **Literature comparison:** TTSA's results come from far longer runs on different hardware, so they
  bound what is achievable rather than offering a matched comparison; and we could not access the full
  text of Khelifa et al. (2020), so their GA is compared only qualitatively.
- **Repair is not charged for its attempts**, which favours GA-repair in Section 6.3.
- **NL4 is too small to separate the methods**: even random search solves it.
- **Reachability vs convergence:** the circle-method encoding reaches one structural family of
  round robins, so the best-known schedules may be unreachable for larger n. Section 6.6 shows the
  search stagnates, but cannot say how much of the gap is the encoding and how much is premature
  convergence. On NL6, every GA variant stopped at the same 24,073 (0.66% above best-known),
  which suggests the encoding is the limit there (Section 6.6).
- **Two children per steady-state step** instead of the one presented in Assignment 01; it does
  not change the evaluation count, since both children are scored.
- **Only one setting per parameter is varied at a time** in the sensitivity study, on one
  instance (NL8), so interactions between parameters are not tested.

## 9. Reproducing these results

From the repository root, with the dependencies installed (see README):

```
foreach ($i in "NL4","NL6","NL8","CIRC6","CIRC8","NL10","CIRC10") { python -m GeneticAlgorithm.experiments --instances $i --algorithms GA GA-noX GA-repair HillClimber RandomSearch --budget-per-team 5000 --tag main }
python -m GeneticAlgorithm.experiments --instances LOI10 --algorithms GA GA-noX GA-repair HillClimber RandomSearch --budget-per-team 5000 --tag main
```

Sensitivity study (the default first, then one variant per command):

```
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity --set mutation_rate=0.5 --label mut0.5
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity --set mutation_rate=0.25 --label mut0.25
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity --set penalty_mult=1 --label pen1
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity --set penalty_mult=16 --label pen16
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity --set population_size=50 --label pop50
python -m GeneticAlgorithm.experiments --instances NL8 --algorithms GA --budget-per-team 5000 --tag sensitivity --set population_size=200 --label pop200
```

AtMost = 2 and the larger budget:

```
foreach ($i in "NL6","NL8","CIRC8") { python -m GeneticAlgorithm.experiments --instances $i --algorithms GA GA-noX HillClimber RandomSearch --budget-per-team 5000 --max-streak 2 --tag atmost2 }
foreach ($i in "NL8","NL10","CIRC8","CIRC10") { python -m GeneticAlgorithm.experiments --instances $i --algorithms GA GA-noX HillClimber --budget-per-team 10000 --tag full_budget }
```

Runs already present in `results/<tag>/runs.csv` are skipped; `--analyse-only` rebuilds the
tables and figures.

## References

Anagnostopoulos, A., Michel, L., Van Hentenryck, P. and Vergados, Y. (2006) 'A simulated annealing approach to the traveling tournament problem', *Journal of Scheduling*, 9, pp. 177-193.

Biajoli, F.L. and Lorena, L.A.N. (2006) 'Mirrored traveling tournament problem: an evolutionary approach', *IBERAMIA-SBIA 2006*, LNCS 4140, Springer, pp. 208-217.

Derrac, J., Garcia, S., Molina, D. and Herrera, F. (2011) 'A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms', *Swarm and Evolutionary Computation*, 1(1), pp. 3-18.

Easton, K., Nemhauser, G. and Trick, M. (2001) 'The traveling tournament problem description and benchmarks', *Principles and Practice of Constraint Programming (CP 2001)*, LNCS 2239, Springer, pp. 580-584.

Google (2026) *Google Maps*. Driving distances between League of Ireland grounds. Available at: https://maps.google.com (accessed 1 December 2026).

Holm, S. (1979) 'A simple sequentially rejective multiple test procedure', *Scandinavian Journal of Statistics*, 6(2), pp. 65-70.

Khelifa, M., Boughaci, D. and Aimeur, E. (2020) 'A new approach based on graph matching and evolutionary approach for sport scheduling problem', *Intelligent Decision Technologies*, 14(4), pp. 565-580.

Van Bulck, D. and Goossens, D. (2023) 'The international timetabling competition on sports timetabling (ITC2021)', *European Journal of Operational Research*, 308(3), pp. 1249-1267.

Van Bulck, D., Goossens, D., Schonberger, J. and Guajardo, M. (2020) 'RobinX: a three-field classification and unified data format for round-robin sports timetabling', *European Journal of Operational Research*, 280(2), pp. 568-580.

Van Bulck, D. et al. RobinX travel repository. Available at: https://www.robinxval.ugent.be/RobinX/travelRepo.php (accessed 27 November 2026).

Verduin, K., Thomson, S.L. and van den Berg, D. (2023) 'Too constrained for genetic algorithms, too hard for evolutionary computing: the traveling tournament problem', *Proc. IJCCI 2023 (ECTA)*, SciTePress, pp. 246-257.

Wikipedia (2026) *2026 League of Ireland Premier Division*. Available at: https://en.wikipedia.org/wiki/2026_League_of_Ireland_Premier_Division (accessed 4 December 2026).

Wilcoxon, F. (1945) 'Individual comparisons by ranking methods', *Biometrics Bulletin*, 1(6), pp. 80-83.
