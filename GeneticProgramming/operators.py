import random
from typing import List, Tuple
from .individual import Individual
from .node import Node
from .population import grow


def pick_node(tree: Node, function_bias: float = 0.9) -> Node:
    """Pick a crossover/mutation point. Koza picks a function node 90% of the time,
    otherwise crossover would mostly just swap single leaves."""
    nodes = tree.nodes()
    functions = [n for n in nodes if n.is_function()]
    if functions and random.random() < function_bias:
        return random.choice(functions)
    return random.choice(nodes)


def subtree_crossover(p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
    """Pick a point in each parent and swap the subtrees rooted there (week 2 slides 17-18)."""
    c1, c2 = p1.copy(), p2.copy()
    n1, n2 = pick_node(c1.tree), pick_node(c2.tree)
    n1_old = n1.copy()
    n1.replace_with(n2)
    n2.replace_with(n1_old)
    c1.fitness = c2.fitness = None   # trees changed, so old fitness is stale
    return c1, c2


def subtree_mutation(ind: Individual, terminals: List, max_new_depth: int = 4) -> None:
    """Replace the subtree at a random point with a new random tree (week 2 slides 20-22), in place."""
    point = pick_node(ind.tree)
    point.replace_with(grow(random.randint(0, max_new_depth), terminals))
    ind.fitness = None
