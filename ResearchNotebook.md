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

*GE Mapping Exercise - Questions & Answers*

Used the grammar from the lecture: `<expr> ::= <expr><op><expr> | <var>`, `<op> ::= + | - | x | /`, `<var> ::= <prc> | <input>`, `<input> ::= a | b`, `<prc> ::= 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5`. 8-bit codons.

Genome: `58 183 74 22 98 41 129 205 66 150`

**Q: Map the genome. What's the phenotype?**

***`0.4 x b`, using 8 codons.***

![GE mapping table](images/ge_mapping_table.png)

***Mistakes we made along the way: counting options from 1 instead of 0 (mod result 1 = the 2nd option), and only writing the replaced bit in the "expression so far" column - you have to swap the leftmost non-terminal and carry the rest of the expression forward. Terminals like `0.4` don't get angle brackets.***

**Q: What do the full tree and the collapsed (GP-style) tree look like?**

***Full tree: one root `<expr>` with three children `<expr>`, `<op>`, `<expr>`. Under them: `<var> -> <prc> -> 0.4`, `<op> -> x`, `<var> -> <input> -> b`. Collapsed tree: the non-terminals disappear, so `x` is the root with children `0.4` and `b`. Non-terminals are just scaffolding for building the expression.***

**Q: How many codons were used and what happens to the rest?**

***8 used, so 66 and 150 don't matter for this individual - every leaf is a terminal, so the mapping is complete. The unused codons are the "unused tail" (non-coding region). They can still matter later: crossover can move them into the coding part, or an earlier mutation can make the tree bigger so they get used.***

**Q: Add `<start> ::= <expr>` as the first rule. What changes?**

***Nothing in the phenotype. The start symbol becomes `<start>`, but it only has one option, so it's applied without using a codon - 58 still goes to `<expr>`. Single-option rules are "free".***

**Q: What happens with these mutations? (a) flip the lowest bit of codon 1, (b) flip the highest bit of codon 1, (c) flip the lowest bit of codon 8**

***(a) 58 -> 59, which is odd, so step 1 picks `<var>` and the whole thing changes: phenotype becomes just `a` using 3 codons. Every later codon gets read by a different rule - the "ripple effect".***

***(b) 58 -> 186, still even, so nothing changes - a neutral mutation. Only the lowest bit decides odd/even. (It would matter if the codon was read by the 6-option rule, since 128 mod 6 = 2.)***

***(c) 205 -> 204, even, so `b` becomes `a`: phenotype `0.4 x a`. Small, local change because it was the last codon used - nothing after it to ripple into.***

***Takeaway: in our GA a flipped bit always changes exactly one thing. In GE the same flip can do nothing, change one leaf, or rebuild the whole program depending on where it lands. Early codons are the most sensitive.***

**Q: Redundancy - how many codons pick `x`, and can different genomes give the same phenotype?**

***`x` is option 2 of 4, so any codon with remainder 2 when divided by 4 (2, 6, 10 ... 254). Remainders cycle every 4 numbers, so 256 / 4 = 64 codons pick `x`.***

***Different genomes giving `a`: `59 183 74` and `13 7 100` both work - all that matters is odd, odd, even. Lots of genomes map to the same program.***

***Good or bad? Bit of both. Good: neutral mutations let the genome change without losing fitness, and that hidden variation can become useful later. Bad: the search space is much bigger than the number of distinct programs, and some mutations do nothing, which could waste evaluations. Also a small bias when the number of options doesn't divide 256 evenly (6 options -> four constants get 43 codons, two get 42).***

**Q: Map `38 142 7 201 95 163 64 226 18 33 58 151`. What happens?**

***It runs out of codons before the tree is finished. After all 12 codons we have `b / 0.1 <op> <expr> <op> <expr> <op> <expr> <op> <expr>` - still 8 non-terminals left. Too many even codons read by `<expr>` keep picking `<expr><op><expr>`, so the tree keeps growing instead of closing off.***

***Options: mark the individual invalid and give it the worst fitness, or "wrap" - go back to the start of the genome and keep reading codons (O'Neill & Ryan 2001). Wrapping normally has a limit on how many times it can happen.***

***Would wrapping save this one? No - checked with a script (`exercises/ge_mapper.py`) and it still hadn't finished after 3 wraps. Re-reading the same codons keeps picking the recursive option, so it just grows forever. That's why you cap the number of wraps and mark it invalid after that.***

====================================================================================================

_Project Proposal: Fantasy Premier League Squad Selection (16/11)_

***Idea: use our GA to pick the best 15-player FPL squad (2 GK, 5 DEF, 5 MID, 3 FWD) within the £100m budget. It's basically a constrained knapsack problem, so it builds directly on the knapsack code we already have. We both play FPL, which makes it interesting for us.***

***Related work: Aribo (2024) used a GA for FPL team selection on the 2023-24 season (MSc thesis, NOVA IMS). Ramezani & Dinh used integer programming on the same season - an ILP solution gives us the true optimum to measure our GA against.***

***Data: vaastav/Fantasy-Premier-League on GitHub - free historical player data and points for each season.***

***Benchmarks: FPL seasons as our sports problems, plus Pisinger's knapsack instances as the external benchmark with published results. Baselines: random search and a hill climber.***

***Possible enhancement: a repair operator for squads that break the budget/position rules, compared against our current penalty approach (ablation).***

***Risks: getting the constraint handling right, and making sure we only use data that was available before each gameweek (no lookahead).***

*Review of the FPL idea against the project spec (17/11)*

***Literature: there isn't much. Most EA work on FPL is theses and blog posts, and the serious work uses integer programming or MDPs (e.g. Matthews et al., AAAI 2012), not GAs. Our published-results comparison would have to come from Pisinger, not FPL. Still need to double-check the Aribo and Ramezani & Dinh references.***

***GA/GP/GE: picking a squad is a natural GA problem, but it isn't a program or expression, so forcing GP or GE onto it would look artificial. The only natural way in is to evolve a points-prediction formula with GP/GE (symbolic regression on player stats) and let the GA pick the squad from it. That's a lot of extra work before 04/12. The spec only asks for "an EA", though, so a strong GA on its own would still be fine.***

***Other concerns: picking a squad in hindsight is easy for integer programming (solved exactly in seconds), so expect "why use a GA at all?" at interview. Several FPL seasons plus knapsack may not count as 3 problems with "varied characteristics". Getting and cleaning the data eats into time we need for 30 runs, stats and the parameter study.***

***Takeaway: FPL is workable as a GA project, but it's thin on literature and weak for showing off GP/GE. We should look at other ideas before committing to it for Assignment 01.***

====================================================================================================

_Project Idea: Exam Timetabling (19/11)_

***Idea: assign every exam to a time slot so that no student has two exams at the same time (hard constraint), while spreading each student's exams out as much as possible (soft constraint). It's a real problem every university has to solve each term.***

***Benchmark: the Carter/Toronto exam timetabling instances (e.g. car91, hec92, sta83, yor83) - real university data, used for ~30 years, so best-known results are published for every instance. The standard cost is the "proximity cost": a student with exams 1, 2, 3, 4 or 5 slots apart adds 16, 8, 4, 2 or 1, summed over all students and divided by the number of students. Lower is better.***

***GA role: evolve the timetable directly. Each individual is a whole timetable (one gene per exam, the value is its slot), not a student - the students are just fixed data used to score it. Clashes are handled with a penalty or a repair operator, so our planned penalty-vs-repair ablation carries straight over.***

***GP role: evolve the rule that builds a timetable instead of the timetable itself. A builder takes the unscheduled exam with the highest score under the rule and puts it in its best clash-free slot, until all exams are placed. The rule is a tree built from exam features like number of conflicts, number of students and number of free slots left. Hand-made rules like "most conflicted exam first" are the baselines. Bader-El-Den, Poli & Fatima (2009) did this with grammar-based GP.***

***GE role: evolve the same kind of rule, but from an integer genome mapped through a grammar (like our GE mapper). The genome is evolved with GA operators and decodes into a GP-style program, so GE ties all three together. Sabar et al. used a GE hyper-heuristic on the same Carter instances.***

***Worked toy example (5 exams, 6 students, 4 slots): a GA crossover + one mutation reached the optimal timetable (cost 12.67 per student), while the hand-made rule gave 16.0 and our GP and GE rules both gave 14.0. One parent looked perfect on proximity but had a clash, which showed the clash penalty has to dominate the fitness.***

***Why it's interesting: the GA finds one good timetable but has to start again for every instance, while a GP/GE rule can be trained on some instances and tested on unseen ones. "Evolve the solution or evolve the algorithm?" is a good question to analyse, and all three can be compared on the same instances against published results.***

***Concerns: a large instance like car91 (543 exams) makes the GA's search space huge, and the timetable builder for GP/GE is extra code. Still need to check that the papers above report per-instance results we can match.***

====================================================================================================

_Reading: GE Initialisation Papers (17/11)_

*Ryan & Azad (2003) - Sensible Initialisation in Chorus (EuroGP 2003)*

**Claim:** ***A ramped half-and-half style initialisation ("sensible initialisation") gives better starting populations than random genomes in a grammar-based EA (Chorus).***

**Methods:**
- ***Label each grammar rule as recursive or not, and record the minimum depth it needs to finish.***
- ***Build trees directly from the grammar with Grow and Full (depths 5, 10, 15), recording the choices as the genome.***
- ***Compared with random initialisation on quartic regression, Santa Fe ant and 6-multiplexer: 100 runs, population 500, 250 generations.***

**Results:**
- ***Random initialisation left 43-61% of individuals unable to finish mapping; sensible initialisation left almost none.***
- ***Higher average fitness (especially early on) and better success rate on regression and multiplexer.***
- ***On Santa Fe ant, random initialisation won in the long run. Tree depth made little difference.***

**Deductions:**
- ***The gains come from more valid individuals plus more structural diversity.***
- ***A broad spread of valid individuals matters more than the exact depth.***
- ***The ant result reflects a weak benchmark (and success measure) rather than a flaw in the method.***

*Nicolau (2017) - Understanding Grammatical Evolution: Initialisation (GPEM 18(4))*

**Claim:** ***Depth-based initialisation (including sensible initialisation) suits linear GE poorly; size-based PTC2 is the best option.***

**Methods:**
- ***Compared six initialisers (RND, RVD, SI, PIGrow, PTC2, PTC2D), first by analysing the populations they create, then by full runs.***
- ***16 regression and classification benchmarks, 42 grammars, 100 runs each, ranked by how quickly each matched the best result at generation 50.***

**Results:**
- ***PTC2 had the best and most consistent rank, and always caught up by generation 100.***
- ***RVD (random, with invalids and duplicates removed) was a strong second.***
- ***SI and PIGrow performed worst, and removing duplicates didn't help them. SI only did better on the Boolean problems.***

**Deductions:**
- ***Ramping by depth gives a narrow range of sizes, bushy trees and duplicates, which evolve badly under GE's linear operators.***
- ***PTC2 is the recommended default for GE when there's no domain knowledge; RVD is the easy compromise.***

***Takeaway for us: our GE mapper currently assumes plain random genomes (RND). Adding RVD would only take a few lines if we end up using GE.***

====================================================================================================

_Second Thoughts: Exam Timetabling (24/11)_

***We're having second thoughts about going with pure exam timetabling. A few other groups in the class are doing exam timetabling on the Carter instances too, so our project wouldn't stand out much. We want ours to be a bit more unique.***

***What we'd like to keep from it: the general shape of the problem (putting events into time slots with hard and soft constraints), the penalty-vs-repair comparison, and having real benchmark instances with published results.***

***Takeaway: look for a timetabling problem that keeps all of that but that other groups aren't doing, and focus on a GA.***

====================================================================================================

_Project Idea: Sports Fixtures (24/11)_

***Looking into sports fixtures instead. It's basically the same kind of problem as exam timetabling - instead of putting exams into slots, we're putting games into rounds - but it's a lot less crowded and it's more interesting for us since we both follow sport.***

***The standard version is the Travelling Tournament Problem (TTP). Every team plays every other team twice, once at home and once away (a "double round robin"), and every team plays exactly once per round. With n teams that's 2(n-1) rounds, so 6 rounds for 4 teams and 18 for 10.***

***Hard constraints: no team can have more than 3 home or away games in a row ("AtMost"), and two teams can't play each other in back-to-back rounds ("NoRepeat").***

***Fitness: total distance travelled by all teams across the season - lower is better. Teams start at home, travel between away games without going home in between, and return home at the end.***

***Benchmarks: from a first look there are standard TTP instances (the "NL" instances, based on real US baseball teams) with best-known results kept online, and a timetabling competition on sports fixtures (ITC2021). Need to look into the literature properly before committing.***

***Initial thought on the GA side: each individual would be a whole season's fixture list, same as an individual being a whole timetable in the exam idea. The tricky part will be making sure the fixture list is actually a valid round robin.***

====================================================================================================

_Literature: Sports Timetabling (24/11)_

***Easton, Nemhauser & Trick (2001) - "The Traveling Tournament Problem: Description and Benchmarks" (PATAT, Springer LNCS). This is the paper that defined the TTP, based on scheduling Major League Baseball to cut down on travel. It introduced the NL instances (real National League team locations). Michael Trick's website has kept track of the best-known results for these for over 20 years, so this is our external benchmark with published results.***

***Khelifa, Boughaci & Aimeur - a GA for the TTP with a new crossover operator, a constructive algorithm to build starting schedules and a heuristic for ordering the rounds. They report beating earlier methods on all the NL instances. Good one to compare against since it's a GA like ours.***

***Biajoli & Lorena (2006) - a GA combined with simulated annealing on the "mirrored" TTP (the second half of the season is the first half again with home/away swapped). There's also a GA with a swapping method on the same variant (arXiv 1704.04879).***

***Verduin et al. (2023, 2024) - "Too Constrained for Genetic Algorithms, too Hard for Evolutionary Computing: the Traveling Tournament Problem". They argue the constraints are so tight that you can barely generate a valid schedule at random, which makes standard GAs hard to apply. This is a really useful paper for us - it's a critical view we can argue with, and it tells us the representation is the most important design decision.***

***Anagnostopoulos et al. (2006) - TTSA, a simulated annealing approach that's one of the strongest methods on the TTP. Its moves (swap two teams, swap two rounds, swap home/away) could work as our mutation operators. Still need to double-check this reference.***

***Van Bulck & Goossens (2023) - "The International Timetabling Competition on Sports Timetabling (ITC2021)", European Journal of Operational Research 308(3). Double round robin instances with lots of different constraint types. Most of the strong entries used simulated annealing, iterated local search or fix-and-optimize. Probably too much work to fit in before 04/12 (XML format, lots of constraint types), so it's an optional extra.***

***We like the idea - there's plenty of literature, there's a proper benchmark with best-known results, and a GA fits it well. It also answers the "why not just use integer programming?" question that FPL had, because the TTP is hard enough that some of the bigger instances still don't have proven optimal solutions.***

***Representation: we looked at two options. (1) Store the fixture list directly as a table (teams x rounds) - this can reach any schedule, but random tables are almost never valid and normal crossover breaks it, so it needs custom operators and repair (the problem Verduin et al. describe). (2) The "circle method" - a standard template that always gives a valid round robin. The genome stores a permutation of the teams (which team goes in which spot in the template), a permutation of the rounds (what order they're played in) and home/away bits. Every genome decodes to a valid round robin, so normal permutation crossover (OX/PMX) and swap mutation just work.***

***We're going with the circle method - it's much less risky with the deadline and fits our existing GA. The downside is that it can't reach every possible fixture list (for bigger leagues there are lots of structurally different round robins and the template only gives one kind), so the true optimum might be out of reach. We'll mention that as a limitation. AtMost/NoRepeat can still be broken, so we'll handle them with a penalty or repair - which gives us our penalty-vs-repair comparison again.***

***Possible benchmarks: NL4-NL10 (different sizes), the CIRC instances (made-up circular distances, also on Trick's site) and a real league we build ourselves (e.g. League of Ireland with real distances). Baselines: random search and a hill climber. Interesting experiment: run the GA with and without crossover to test the Verduin et al. claim.***
