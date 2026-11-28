# genetic operators that work directly on genomes (lists)
import random
from typing import List, Sequence, Tuple


def one_point(g1: List[int], g2: List[int]) -> Tuple[List[int], List[int]]:
    """Swap tails at a random cut point (L03 slide 3).
    Cut is in 1..len-1 so each child gets at least one gene from each parent."""
    n = len(g1)
    if n < 2:
        return g1[:], g2[:]
    cut = random.randint(1, n - 1)
    return g1[:cut] + g2[cut:], g2[:cut] + g1[cut:]


def bit_flip(genome: List[int], rate: float) -> None:
    """Flip each bit independently with probability `rate` (in place)."""
    for i in range(len(genome)):
        if random.random() < rate:
            genome[i] = 1 - genome[i]


def uniform(g1: Sequence[int], g2: Sequence[int]) -> Tuple[List[int], List[int]]:
    """Each position comes from either parent with probability 0.5."""
    c1, c2 = [], []
    for a, b in zip(g1, g2):
        if random.random() < 0.5:
            c1.append(a); c2.append(b)
        else:
            c1.append(b); c2.append(a)
    return c1, c2


def order_crossover(p1: Sequence, p2: Sequence) -> Tuple[list, list]:
    """Order crossover (OX) for permutations.

    Child 1 keeps a random slice of p1 in place; the empty positions are
    filled left to right with the remaining items in the order they appear
    in p2. Child 2 is the same with the parents swapped. Children are always
    valid permutations (no duplicates, nothing missing).

    Example: p1 = [A B C D], p2 = [D C B A], slice = positions 1..2
             child 1 = [_ B C _] -> fill with D, A -> [D B C A]
    """
    n = len(p1)
    i, j = sorted(random.sample(range(n + 1), 2))
    return _ox_child(p1, p2, i, j), _ox_child(p2, p1, i, j)


def _ox_child(keep: Sequence, fill: Sequence, i: int, j: int) -> list:
    kept = set(keep[i:j])
    rest = iter([x for x in fill if x not in kept])
    return [keep[k] if i <= k < j else next(rest) for k in range(len(keep))]


def swap_two(seq: list) -> None:
    """Swap two different random positions (in place)."""
    a, b = random.sample(range(len(seq)), 2)
    seq[a], seq[b] = seq[b], seq[a]
