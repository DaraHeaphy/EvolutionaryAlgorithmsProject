Students:
Dara Heaphy | Student ID: `23369914`
Patrick Walsh | Student ID: `23372176`

*This file will serve as our joint research notebook over the course of this module (CS6524).*

====================================================================================================

_Week 1: Introduction to Evolutionary Algorithms_ 

This week we only have one day of lectures with James, but we thought it might be useful to document
interesting points mentioned by James through word-of-mouth regarding how we should approach our projects.

*Topic 1 - Genetic Algorithms*

Notes
***He mentioned that our population's average fitness should generally trend upwards if we use steady-state selection technique, however sometimes generational method could cause slight drops in overall fitness.*** 

***He mentioned that we can weight our 'fitness score' in whatever way we want - we can choose which traits are most/least important***

***He mentioned that multi-parent reproduction techniques could become too noisy. This was in reference to whether always relying on 2 parents per generation was too narrow of a bottleneck - something to note.*** 

***For stopping conditions - it depends. We can choose our own stopping conditions based on our own research - but we must be prepared to defend them***

***Make sure we keep track of all of our tweaking/tuning of our optimisations***

***He mentioned there might be some good Python libraries for GA, GE and GP. After a quick search, DEAP is the main Python library for GA and GP, and GRAPE (built on DEAP) for GE. However, the project criteria ban EA frameworks for any part of our system, so we've ruled these out and are implementing every EA component ourselves. They may still be useful as a reference for how others structure things.***

***Something we need to think about now - Data type for individuals in our population, necessary classes and components we'll need for things like comparing individuals, removing individuals from populations, selections techniques etc. Just need to think about these things for now.***

***Algorithm should be separate from the task***

_Week 2: Genetic Algorithms_

This week the goal is for us to become acquainted with Genetic Algorithms, and start designing one of our own to complete simple problems like OneMax and the knapsack problem. 

***As a team we spent time on Monday and Friday this week planning out and designing a Genetic Algorithm designed to try and find the "optimal" individual for the OneMax problem***

***We saw that our "target" stopping condition (AKA an Individual who's Genome was all 1's was created) was being hit after a certain number of runs, but we also noted that we'd need to set a `max_generations` value to make sure there was a stopping condition in case an Individual that hit our target wasn't produced***

_Genetic Programming Introduction_

During the Friday afternoon session we got an introduction to Genetic Programming. Below are some notes we took during the session.

***Two main properties of GP: Sufficiency and Closure***
`Suffiency: The function and terminal sets together must be able to express a solution to the problem`

`Closure: Every function node must be able to accept the outputs of any other functions nodes in thre tree without raising an error`

***In terms of comparing GP with GA, GA seems to be trying to optimise the values when you already have the structure of the solution, whereas GP is the inverse, trying to optimise the structure when you already have the values. Nice for mental model.*** 

***For crossover points, any random function nodes on either tree can be selected as the crossover point. Thanks to the closure principle, both nodes should be able to accept the outputs of the nodes 'above' them in the tree, so there should be no issue choosing the crossover points at random.***

_Week 3: Koza's GP Problems_

This week's lecture built on the GP introduction by looking at how Koza (1992) specifies every GP problem in the same way, and worked through some of his classic problems.

***Koza's five preparatory steps: (1) terminal set, (2) function set, (3) fitness measure, (4) control parameters, (5) termination criterion. Every problem in the book is defined using these, laid out in a "tableau". This seems like a useful template for us too - even if we stick with a GA, writing our design out as a tableau would make the representation/fitness/parameters/termination sections of our documentation much clearer.***

***Three kinds of fitness: `Raw fitness` is the problem-specific score (food eaten, error, points). `Standardized fitness` restates it so 0 is always best. `Adjusted fitness = 1 / (1 + standardized)`, which lies between 0 and 1 with bigger being better - this is what fitness-proportionate (roulette wheel) selection works from. `Hits` (number of fitness cases handled correctly) is reported for readability but not used by selection.***

***Artificial ant (Santa Fe trail): 32x32 toroidal grid, 89 food pellets, 400 time-step limit. Terminals are actions (ADVANCE, TURN-LEFT, TURN-RIGHT), functions are IF-FOOD-AHEAD, PROGN2, PROGN3. Interesting point: the time limit is part of the fitness measure - it stops programs looping forever. Also only one fitness case (one trail), which raises the question of whether a solution generalises at all.***

***Koza's usual parameters: population 500, 51 generations (gen 0 + 50), ~90% crossover, ~10% reproduction, ramped half-and-half initialisation, fitness-proportionate selection. James pointed out no mutation was used here.***

***Pac-Man: GP evolves task priorities (eat pills, avoid monsters, chase blue monsters, collect fruit). The order of tests in the tree IS the strategy, and crossover reorders priorities by swapping subtrees. Pac-Man is deterministic; Ms. Pac-Man is not, so a single game becomes a noisy fitness case - Alhejali & Lucas averaged 5 games per agent during evolution and 100 for the final pick. Relevant to us: with a stochastic algorithm, one run tells you very little, which is the same reason the project needs 30 runs per configuration.***

***Symbolic regression: examples included the quartic x^4 + x^3 + x^2 + x, constant creation (2.718x^2 + 3.1416x) using ephemeral random constants, cos 2x, sequence induction and Kepler's third law. Protected division `%` returns 1 when dividing by 0 so closure holds. The quartic has a Horner-form solution that only needs X, + and x - so a smaller function set can still be sufficient.***

***We were given a symbolic regression exercise (11 samples, MSE fitness, ERCs in [-5, 5], ramped half-and-half, subtree crossover/mutation, depth limit). We haven't attempted it yet - we're going to decide this week whether our project will be GA- or GP-based, and that will decide how much time it's worth.***

====================================================================================================

_Sources of Inspiration_

Below are a few papers we came across while thinking about how to benchmark and tune our GA. We've only skimmed these so far, but each one already seems relevant to decisions we need to make, so we're noting them down now and will come back to read them properly.

*Source 1 - Benchmarking Discrete Optimization Heuristics with IOHprofiler*

`Doerr, C., Ye, F., Horesh, N., Wang, H., Shir, O.M. & Baeck, T. (2020). Benchmarking discrete optimization heuristics with IOHprofiler. Applied Soft Computing, 88, 106027. DOI: 10.1016/j.asoc.2019.106027`

***From a first look, this paper puts together a set of discrete benchmark problems and runs baseline algorithms on them. OneMax is one of the problems, which is handy since that's what we've already started with.***

***The main thing we took from it is that it could give us an established external benchmark with published results. Instead of only testing on our own version of OneMax, we might be able to compare our GA against the numbers in this paper.***

***Still need to look at: exactly how they set up their runs (evaluation budget, problem sizes, how many runs) so that any comparison we make is actually fair. Also want to check which of the other problems (e.g. LeadingOnes) would suit our GA.***

*Source 2 - A Practical Tutorial on Nonparametric Statistical Tests*

`Derrac, J., Garcia, S., Molina, D. & Herrera, F. (2011). A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms. Swarm and Evolutionary Computation, 1(1), 3-18. DOI: 10.1016/j.swevo.2011.02.002`

***Seems to be the go-to guide for how to statistically compare EAs. It covers both pairwise comparisons (one algorithm vs another) and multiple comparisons (several at once).***

***Seems very relevant since we'll need 30+ runs per configuration and a test like Wilcoxon to back up any claim that one setup is better than another. Our takeaway for now is that we should build seed tracking and result logging into our code early, rather than trying to add it at the end.***

***Still need to look at: their recommendations section at the end, and which test fits which situation (e.g. comparing two configs vs comparing our GA, a hill climber and random search together).***

*Source 3 - How Genetic Algorithms Really Work: Mutation and Hillclimbing*

`Muehlenbein, H. (1992). How genetic algorithms really work: Mutation and hillclimbing. In Parallel Problem Solving from Nature 2 (PPSN II), pp. 15-26.`

***This paper is commonly credited as the source of the 1/n per-bit mutation rate (where n is the length of the bit string).***

***This caught our attention because our current config uses a per-bit mutation rate of 0.1, which we took from the lecture slides. For a long OneMax string that's a lot higher than 1/n - e.g. for n = 100, 1/n would be 0.01. We're not sure yet whether our rate is hurting us, but it seems worth testing.***

***Possible experiment: compare mutation_rate = 0.1 against 1/n (and a few values in between) over 30 runs each. That would double as part of the parameter sensitivity study we need anyway.***

***Still need to look at: whether the 1/n argument holds for a population-based GA with crossover like ours, or mainly for mutation-only algorithms.***

====================================================================================================

_Progress & Design Decisions (15/11)_

***Moved our GA code (steady-state GA, OneMax and knapsack) into this repository and added a .gitignore. Until now it had been developed outside the repo.***

***Noticed our `config.py` says the defaults come from L03 slide 11, but that slide actually gives a mutation rate of 0.05, not the 0.1 we used. Need to correct either the value or the comment - and it ties in with the 1/n question from Muehlenbein (1992) above. Plan: compare 0.1, 0.05 and 1/n over 30 runs each.***

***Knapsack fitness: the slides suggest a score of 0 for overweight solutions. We instead penalise in proportion to the excess weight (penalty = best value/weight ratio, so adding weight never pays off). Reason: a flat 0 gives the GA no gradient to follow back towards feasible solutions. Need to back this up with a source or an experiment.***

***Tournament selection: the slides describe picking the two best from one tournament; we run two separate tournaments of size 3, one per parent. Need to justify (Goldberg & Deb 1991).***

***Open decision: GA vs GP for the project. Leaning GA since the code and benchmarks (IOHprofiler, Pisinger knapsack) are already lined up, but waiting until later to decide.***


_Week 4: Grammatical Evolution 


James mentioned that it was appropriate to choose a problem that already exists and that you do not have to come up with a completely unique problem, you do however need to justify why you chose your problem and wnhy it's intersting for our group.

Working on practising the mapping covered in the lecture, will add notes below as I go:

***A codon is a fixed-size chunk of the genome read as an integer, which picks an option from whichever grammar rule is being applied when the codon comes up next***

***When expanding the leftmost non-terminal in GE, the production chosen is at position (next codon mod number of options in that rule), counting from 0. Rules with only one option are applied without using a codon***


