# Design Document: A Genetic Algorithm for the Travelling Tournament Problem

CS6524 Evolutionary Algorithms, Assignment 02. Dara Heaphy (23369914) and Patrick Walsh (23372176).

> DRAFT. Items marked **TODO** need a decision or a detail from the team.

## 1. Overview

The system is a steady-state genetic algorithm, written from scratch in Python, for the
Travelling Tournament Problem (TTP) (Easton, Nemhauser and Trick, 2001): build a double round
robin fixture list that minimises the total distance teams travel, with no more than three
consecutive home or away games (AtMost) and no rematch in the next round (NoRepeat).

The central design decision is the representation. Verduin, Thomson and van den Berg (2023)
argue that the TTP is too constrained for GAs because random schedules are almost never valid.
Our genome describes how to fill in a fixed circle-method template, so **every genome decodes
to a valid double round robin**; only AtMost and NoRepeat can still be broken, and these are
handled by a penalty or by repair.

### Design goals and constraints

- **Every individual is a valid round robin**
  - Trade-off accepted: Cannot reach every possible fixture list
  - Reason: Random TTP schedules are almost never valid (Verduin et al., 2023)
- **Standard, explainable operators**
  - Trade-off accepted: Less power than problem-specific crossovers
  - Reason: Easy to test and justify; fits our existing GA
- **Fair comparison with baselines and the literature**
  - Trade-off accepted: Fixed evaluation budget rather than "run until good"
  - Reason: Results only mean something under matched conditions
- **Fully reproducible**
  - Trade-off accepted: Every run seeded and its seed recorded
  - Reason: 30 runs per configuration, any run can be repeated

Constraints: software deadline 4 December 2026; no EA frameworks; two developers.

### Language

Python 3.13 (3.13.1 used for the reported results). Our week-two GA was already in Python; the code stays short and readable, which
matters because both of us must explain all of it; and NumPy, SciPy and matplotlib cover the
statistics and plots. Python is slow per evaluation (about 0.15 ms for an NL10 schedule), so
experiments run in parallel processes (Section 9).

## 2. Architecture

### Module structure

```mermaid
flowchart LR
    subgraph Entry
        main[main.py<br/>demo runs]
        exp[experiments.py<br/>parallel, resumable batches]
    end
    subgraph Engine
        cycle[cycle.py<br/>steady-state GA loop]
        sel[selection.py<br/>tournament, negative tournament]
        pop[population.py]
        ind[individual.py]
        ops[operators.py<br/>OX, uniform, one-point, swap, bit flip]
        cfg[config.py]
        base[baselines.py<br/>random search, hill climber]
    end
    subgraph Problems
        pb[problems/base.py<br/>Problem interface]
        ttp[problems/ttp.py<br/>instances, template, decoder,<br/>cost, repair]
        inst[(problems/instances/<br/>NL and LOI distance files)]
        warm[onemax.py, knapsack.py]
    end
    subgraph Reporting
        trk[tracking.py<br/>best feasible schedule]
        ana[analysis.py<br/>statistics, tests, figures]
    end
    exp --> cycle & base & trk & ana
    main --> cycle
    cycle --> sel & pop & ind & cfg
    cycle -->|random_genome, crossover,<br/>mutate, evaluate| pb
    base --> pb
    pb --> ttp & warm
    ttp --> ops
    ttp --> inst
    trk -->|wraps| ttp
```

The engine never looks inside a genome. It asks the problem to create, recombine, mutate and
score genomes through the `Problem` interface, so the same loop runs OneMax, knapsack and the
TTP. Adding the TTP was mostly one new file.

### Algorithm flow

```mermaid
flowchart TD
    A[Load instance; build circle-method template] --> B[Initialise 100 random genomes; evaluate each]
    B --> C{Budget left and<br/>best-known not reached?}
    C -- no --> Z[Return best individual;<br/>tracker reports best feasible schedule]
    C -- yes --> D[Select two parents:<br/>two tournaments of size 3]
    D --> E{Crossover?<br/>p = 0.9}
    E -- yes --> F[OX on team permutation and round order;<br/>uniform crossover on venue bits]
    E -- no --> G[Copy the parents]
    F --> H[Mutate each child:<br/>one move - swap teams, swap rounds or flip venue]
    G --> H
    H --> I[Optional repair, then decode and score each child]
    I --> J[Each child replaces the loser of a negative tournament<br/>of size 3 if it is fitter]
    J --> C
```

## 3. Representation

A genome (`TTPGenome`) for n teams has three parts:

- **`team_perm`**
  - Type: permutation of the teams
  - Length: n
  - Meaning: team at each template position
- **`round_order`**
  - Type: permutation of the template rounds
  - Length: 2(n - 1)
  - Meaning: which template round is played in each slot
- **`home_bits`**
  - Type: bits
  - Length: n(n - 1)/2
  - Meaning: for each first-half game, whether its first position is at home; the return leg is reversed

Length: 16 genes for 4 teams, 73 for 10 teams.

**Template.** The circle method builds the first half of a round robin: position n - 1 stays
fixed and the others rotate one step per round, giving n - 1 rounds in which every pair of
positions meets once. The second half repeats these games with venues reversed.

**Decoding.** Put team `team_perm[p]` at each position p; play template round `round_order[s]`
in slot s; set each venue from its bit (reversed in the second half). Because the template is a
valid double round robin and the genome only relabels teams, reorders rounds and chooses venues,
every genome decodes to a valid double round robin: every pair meets twice, once at each ground,
and every team plays once per round.

**What can still break.** AtMost (the venue bits can give a team too many home or away games in
a row) and NoRepeat (the round order can place a game next to its return leg).

**Trade-off: reachability.** Relabelling and reordering never change which positions meet in
the same round, so the encoding reaches one structural family of round robins. For larger n
the best-known schedules may lie outside it. We accepted this in exchange for validity. With
double the budget the search did not improve further (test report, Section 6.6), consistent
with an encoding ceiling, premature convergence, or both.

**Alternative rejected:** storing the fixture table directly (any schedule reachable, but random
tables are almost never valid and standard crossover breaks the pairings, so custom operators
and repair are needed; the problem Verduin et al. describe).

## 4. Fitness function

```
cost    = total distance + w x (AtMost breaks + NoRepeat breaks)        (minimised)
fitness = -cost                                                          (the engine maximises)
```

- **Distance:** each team starts at home, travels to each away venue in order, going straight
  from one away game to the next (a road trip), returns home before a home game, and ends at
  home. Distances come from the instance's distance matrix; the total is summed over teams.
- **AtMost:** a run of L consecutive home (or away) games with L > 3 counts L - 3 breaks, so a
  longer run is penalised more.
- **NoRepeat:** each pair meeting in consecutive rounds counts one break.
- **Penalty weight w = 4 x the longest distance in the instance.** Flipping one venue changes two
  teams' trips, and each change is bounded by a there-and-back of the longest leg, so no single
  break can save more distance than it costs. The sensitivity study tests 1x and 16x.
- **Feasible** means zero breaks. The best feasible schedule of each run is recorded separately
  by `tracking.py` and is what we report.

Correctness: a unit test checks the distance of the 4-team season on presentation slide 3
against a hand calculation (11,110 on NL4), and others check the break counters.

## 5. Initialisation

Each individual is two random permutations and random venue bits. Every initial individual is
already a valid round robin and the population starts diverse. No constructive heuristic is
used, so that results reflect the GA itself (unlike Khelifa et al., 2020, who start from a
graph-matching schedule).

## 6. Operators

### Selection

Two independent tournaments of size k = 3 choose the two parents. One parameter sets the
selection pressure: the worst individual can never win, and larger k favours the best more.

### Crossover (rate 0.9)

- **Order crossover (OX)** on `team_perm` and on `round_order`: one child keeps a random slice of
  the first parent in place and fills the gaps, left to right, with the remaining items in the
  order they appear in the second parent; the second child swaps the parents' roles. Children are
  always valid permutations. Example: [A B C D] and [D C B A] with slice positions 1-2 give
  [D B C A].
- **Uniform crossover** on `home_bits`: each bit comes from either parent with probability 0.5.
- One-point crossover is not used on permutations because it creates duplicates.

### Mutation

Each child receives a move with probability equal to the mutation rate (1.0: exactly one move
per child), chosen at random from the three moves of TTSA (Anagnostopoulos et al., 2006):

- **Swap teams**
  - Genome change: swap two entries of `team_perm`
  - Effect on the schedule: two teams exchange their whole fixture lists
- **Swap rounds**
  - Genome change: swap two entries of `round_order`
  - Effect on the schedule: two rounds exchange slots
- **Flip venue**
  - Genome change: flip one bit of `home_bits`
  - Effect on the schedule: a pair swaps venues in both legs

TTSA's two partial-swap moves are not used: they would break the circle-method structure. Anagnostopoulos et al. (2006) report that the three simple moves alone do not explore the whole search space and lead to suboptimal solutions on larger instances, which is a cost of our encoding (see the test report, Sections 6.6 and 7).

### Replacement

Steady-state: each child replaces the loser of a negative tournament of size 3 (pick three at
random, the least fit is the candidate) only if the child is fitter. The population changes
gradually and good schedules survive.

### Constraint handling: penalty or repair

- **Penalty (default):** broken schedules stay in the population with the penalised cost, so the
  GA can pass through infeasible regions (the approach that works for TTSA).
- **Repair (`GA-repair`):** before scoring, up to 50 random venue flips and round swaps are tried,
  keeping any change that does not increase the number of breaks. The repaired genome is kept
  (Lamarckian). Repair attempts are not counted as evaluations, a limitation discussed in the
  test report.

### Optional local search (memetic variant)

`local_search_steps` > 0 applies that many single-move hill-climbing steps to each child, keeping
a move if it is no worse; each step counts against the budget. Implemented and tested, but not
part of the final experimental study (Section 10).

## 7. Termination

A run stops when the evaluation budget is used up, or when the best individual reaches the
instance's best-known value (checked once per generation, that is every population-size
children). The budget is a fixed number of fitness evaluations, 5,000 x n in the main
experiments, so every method is compared on the same amount of search regardless of hardware.

## 8. Parameter settings

- **Population size**
  - Value: 100
  - Rationale: Presented value; large enough for diversity at 20,000-50,000 evaluations. Sensitivity: 50, 200
- **Crossover rate**
  - Value: 0.9
  - Rationale: Standard GA setting (module lectures); 0.0 for the crossover ablation
- **Mutation rate**
  - Value: 1.0 (one move per child)
  - Rationale: Every child differs from its parent; matches TTSA's single-move neighbourhood. Sensitivity: 0.5, 0.25
- **Tournament size (selection and replacement)**
  - Value: 3
  - Rationale: Moderate selection pressure with one parameter (Goldberg and Deb, 1991)
- **Penalty weight w**
  - Value: 4 x longest distance
  - Rationale: No single break can pay for itself (Section 4). Sensitivity: 1x, 16x
- **Repair attempts**
  - Value: 50
  - Rationale: Enough to remove most breaks without dominating run time
- **AtMost limit**
  - Value: 3 (also 2)
  - Rationale: Standard TTP setting; 2 tests tighter constraints
- **Evaluation budget**
  - Value: 5,000 x n (also 10,000 x n)
  - Rationale: Scales with problem size; fits the time available. Doubling it changed almost nothing because runs stop improving after about a fifth of the budget (test report, Section 6.6)
- **Runs per configuration**
  - Value: 30, seeds 1000 to 1029
  - Rationale: Required by the assignment; enough for rank-sum tests

The pilot runs and the NL8 sensitivity study (test report, Section 6.4) informed these values.

## 9. Experiments and reporting tools

- `experiments.py` runs every algorithm x instance x seed combination across worker processes,
  appends each result to `results/<tag>/runs.csv` as soon as it finishes, and skips runs already
  recorded, so a batch can be interrupted and restarted. `--set key=value` and `--label` create
  variants for the sensitivity study; `--max-streak` changes the AtMost limit.
- `tracking.py` wraps the problem to record the best feasible schedule and when it was found,
  without changing the engine.
- `analysis.py` produces the summary statistics, Holm-corrected Wilcoxon rank-sum tests and
  convergence and box plots.
- Reproducibility: each run seeds Python's random number generator with its own seed at the
  start; runs execute in separate processes, so a run's result depends only on its seed.

## 10. Links to the literature

- **Problem, NL instances, road-trip distance, AtMost = 3, NoRepeat**: Easton, Nemhauser and Trick (2001)
- **Best-known values for NL and CIRC**: RobinX (Van Bulck et al., 2020), successor to Trick's benchmark site
- **Always-valid encoding**: Response to Verduin, Thomson and van den Berg (2023)
- **Circle (polygon) method as the template**: Used by Biajoli and Lorena (2006) to seed a GA; we use it as the whole encoding
- **Mutation moves (swap teams, swap rounds, flip venues)**: TTSA, Anagnostopoulos et al. (2006)
- **Penalty for infeasible schedules**: TTSA's search through infeasible schedules
- **Comparison GA**: Khelifa, Boughaci and Aimeur (2020): GA with a problem-specific crossover
- **Tournament selection**: Goldberg and Deb (1991)
- **Crossover ablation as the key test**: Verduin et al. (2023)'s claim that the TTP is too constrained for GAs

## 11. Changes from the Assignment 01 design

- **One child per steady-state step (slide 12)**
  - Implemented: Two children per step
  - Reason: Kept the steady-state design of our existing GA; both children are evaluated, so budgets stay comparable
- **Penalty weight w left to pilot runs**
  - Implemented: 4 x the longest distance
  - Reason: Guarantees a break never pays (Section 4); tested in the sensitivity study
- **Mutation rate left to pilot runs**
  - Implemented: 1.0, interpreted as the chance of one move per child
  - Reason: Every child changes; values below 1 tested in the sensitivity study
- **Python with NumPy and matplotlib only (slide 13)**
  - Implemented: SciPy added
  - Reason: Wilcoxon rank-sum test; general-purpose libraries are permitted
- **Three ablations, including GA vs memetic GA (slide 15)**
  - Implemented: Crossover and penalty vs repair only
  - Reason: Time; the memetic option is implemented and tested but exploratory runs showed no improvement
- **Sensitivity study of mutation rate, w and population size**
  - Implemented: Done on NL8 only, one parameter at a time
  - Reason: Time
- **AtMost limits 1 to 3**
  - Implemented: 3 and 2
  - Reason: Time: the experiments had to fit before the deadline
- **League of Ireland instance with real road distances**
  - Implemented: Implemented as planned: 10 clubs of the 2026 Premier Division, driving distances between grounds (`LOI10.txt`)
  - Reason: No change
- **ITC2021 instance (optional)**
  - Implemented: Not used
  - Reason: Optional; time
- **Fixed evaluation budget (e.g. 100,000)**
  - Implemented: 5,000 x n (and 10,000 x n)
  - Reason: Scales with instance size; fits the time available
- **One seeded random generator per run**
  - Implemented: Python's generator seeded per run, one run per process
  - Reason: Same effect: each run is fully determined by its seed
- **(not presented)**
  - Implemented: Best-feasible tracker; parallel, resumable runner; Holm correction
  - Reason: Reporting the best valid schedule, and running 30 seeds per configuration in the time available

## Appendix A: AI usage declaration

**TODO (both):** complete one row per use, with prompt and output extracts. Patrick's uses with
Claude so far are listed as a starting point; Dara to add his own.

- **1**
  - Who: Patrick
  - Tool and model: Claude (Opus 5.5), claude.ai
  - Task: Understanding the presentation material (NP-hardness, circle method, TTSA, statistics)
  - Prompt (extract): **TODO**
  - Output (extract): Explanations
  - Kept / changed / rejected: Used for understanding only
  - How validated: Checked against lecture notes and papers
- **2**
  - Who: Patrick
  - Tool and model: Claude (Opus 5.5)
  - Task: First GA engine refactor and operators
  - Prompt (extract): **TODO**
  - Output (extract): Code (branch `patrick-old-version`)
  - Kept / changed / rejected: Rejected: Dara's implementation already existed
  - How validated: n/a
- **3**
  - Who: Patrick
  - Tool and model: Claude (Opus 5.5)
  - Task: `tracking.py`, `tests/test_ga_components.py`, `analysis.py`, changes to `experiments.py`, README sections
  - Prompt (extract): **TODO**
  - Output (extract): Code
  - Kept / changed / rejected: Kept; verdict bug found in review and fixed
  - How validated: 13 new unit tests; tracker tested to score exactly as `TTP.evaluate`; smoke runs; manual check of NL4 verdict
- **4**
  - Who: Patrick
  - Tool and model: Claude (Opus 5.5)
  - Task: Drafts of the test report and this design document
  - Prompt (extract): **TODO**
  - Output (extract): Text
  - Kept / changed / rejected: **TODO**: edited
  - How validated: Numbers checked against `results/`
- **5**
  - Who: Dara
  - Tool and model: **TODO**
  - Task: **TODO**

## References

Anagnostopoulos, A., Michel, L., Van Hentenryck, P. and Vergados, Y. (2006) 'A simulated annealing approach to the traveling tournament problem', *Journal of Scheduling*, 9, pp. 177-193.

Biajoli, F.L. and Lorena, L.A.N. (2006) 'Mirrored traveling tournament problem: an evolutionary approach', *IBERAMIA-SBIA 2006*, LNCS 4140, Springer, pp. 208-217.

Easton, K., Nemhauser, G. and Trick, M. (2001) 'The traveling tournament problem description and benchmarks', *Principles and Practice of Constraint Programming (CP 2001)*, LNCS 2239, Springer, pp. 580-584.

Goldberg, D.E. and Deb, K. (1991) 'A comparative analysis of selection schemes used in genetic algorithms', *Foundations of Genetic Algorithms*, 1, pp. 69-93.

Khelifa, M., Boughaci, D. and Aimeur, E. (2020) 'A new approach based on graph matching and evolutionary approach for sport scheduling problem', *Intelligent Decision Technologies*, 14(4), pp. 565-580.

Van Bulck, D., Goossens, D., Schonberger, J. and Guajardo, M. (2020) 'RobinX: a three-field classification and unified data format for round-robin sports timetabling', *European Journal of Operational Research*, 280(2), pp. 568-580.

Verduin, K., Thomson, S.L. and van den Berg, D. (2023) 'Too constrained for genetic algorithms, too hard for evolutionary computing: the traveling tournament problem', *Proc. IJCCI 2023 (ECTA)*, SciTePress, pp. 246-257.
