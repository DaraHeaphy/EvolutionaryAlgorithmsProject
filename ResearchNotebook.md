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

***He mentioned there might be some good Python libraries for GA, GE and GP. After a quick search - DEAP seems to be the main currently available Python library gor GA and GP. For GE, GRAPE seems to be the one to use - built on DEAP.***

***Something we need to think about now - Data type for individuals in our population, necessary classes and components we'll need for things like comparing individuals, removing individuals from populations, selections techniques etc. Just need to think about these things for now.***

***Algorithm should be separate from the task***

_Week 2: Genetic Algorithms_

This week the goal is for us to become acquainted with Genetic Algorithms, and start designing one of our own to complete simple problems like OneMax and the knapsack problem. 

***As a team we spent time on Monday and Friday this week planning out and designing a Genetic Algorithm designed to try and find the "optimal" individual for the OneMax problem***

***We saw that our "target" stopping condition (AKA an Individual who's Genome was all 1's was created) was being hit after a certain number of runs, but we also noted that we'd need to set a `max_generations` value to make sure there was a stopping condition in case an Individual that hit our target wasn't produced***

_Genetic Programming Introduction_

During the Friday afternoon session we got an introduction to Genetic Programming. Below are some notes we took during the session.

***Two main properties of GP: Sufficiency and Closure***
`Suffiency: The function and terminal sets together must be able to find a solution to the problem`

`Closure: Every function node must be able to accept the outputs of any other functions nodes in thre tree without raising an error`

***In terms of comparing GP with GA, GA seems to be trying to optimise the values when you already have the structure of the solution, whereas GP is the inverse, trying to optimise the structure when you already have the values. Nice for mental model.*** 

***For crossover points, any random function nodes on either tree can be selected as the crossover point. Thanks to the closure principle, both nodes should be able to accept the outputs of the nodes 'above' them in the tree, so there should be no issue choosing the crossover points at random.***