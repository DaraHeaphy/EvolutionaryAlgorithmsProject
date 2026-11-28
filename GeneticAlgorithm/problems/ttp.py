# Travelling Tournament Problem (Easton, Nemhauser & Trick, 2001) with a circle-method encoding
"""
The genome never stores a fixture list directly. It stores how to fill in a
fixed circle-method template, so every genome decodes to a valid double round
robin (every pair meets twice, once at each venue; every team plays once per
round). Only the two TTP side constraints can still be broken:

  AtMost   - no more than `max_streak` consecutive home (or away) games
  NoRepeat - two teams may not meet in consecutive rounds

Genome (TTPGenome), for n teams:
  team_perm   permutation of the n teams: team_perm[p] is the team at template position p
  round_order permutation of the 2(n-1) template rounds: slot s plays template round round_order[s]
  home_bits   one bit per first-half game (n(n-1)/2 games): 1 = the game's first position is at home.
              The second-half copy of each game has the venue reversed.
"""
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .base import Problem
from ..operators import order_crossover, swap_two, uniform

INSTANCE_DIR = Path(__file__).parent / "instances"

# Best-known total distances for the standard TTP (max 3 in a row, no repeaters).
# Source: RobinX travel repository, https://www.robinxval.ugent.be/RobinX/travelRepo.php
# (successor to Trick's TTP site), accessed 27 Nov 2026. Lower and upper bounds are equal for all of these.
BEST_KNOWN: Dict[str, int] = {
    "NL4": 8276, "NL6": 23916, "NL8": 39721, "NL10": 59436,
    "CIRC4": 20, "CIRC6": 64, "CIRC8": 132, "CIRC10": 242,
}


# --- instances -------------------------------------------------------------
class TTPInstance:
    def __init__(self, name: str, distances: List[List[int]], best_known: Optional[int] = None):
        n = len(distances)
        assert n >= 4 and n % 2 == 0, "the circle method needs an even number of teams (>= 4)"
        assert all(len(row) == n for row in distances), "distance matrix must be square"
        self.name = name
        self.n = n
        self.D = distances
        self.best_known = best_known

    @classmethod
    def load(cls, name: str) -> "TTPInstance":
        """NLn from instances/<name>.txt (a whitespace-separated matrix); CIRCn is generated."""
        if name.upper().startswith("CIRC"):
            return cls.circ(int(name[4:]))
        rows = (INSTANCE_DIR / f"{name}.txt").read_text().split("\n")
        D = [[int(x) for x in row.split()] for row in rows if row.strip()]
        return cls(name, D, BEST_KNOWN.get(name))

    @classmethod
    def circ(cls, n: int) -> "TTPInstance":
        """Venues on a circle; distance = fewest edges between two teams (RobinX definition)."""
        D = [[min(abs(i - j), n - abs(i - j)) for j in range(n)] for i in range(n)]
        return cls(f"CIRC{n}", D, BEST_KNOWN.get(f"CIRC{n}"))


def circle_template(n: int) -> List[List[Tuple[int, int]]]:
    """First half of a round robin by the circle method: n-1 rounds of n/2 pairs.

    Position n-1 stays fixed; the others rotate one step each round.
    Returns positions, not teams: rounds[r] = [(p, q), ...].
    """
    m = n - 1
    rounds = []
    for r in range(m):
        games = [(r, m) if r % 2 == 0 else (m, r)]     # alternate who is listed first for the fixed position
        for k in range(1, n // 2):
            games.append(((r + k) % m, (r - k) % m))
        rounds.append(games)
    return rounds


# --- genome ------------------------------------------------------------------
class TTPGenome:
    __slots__ = ("team_perm", "round_order", "home_bits")

    def __init__(self, team_perm: List[int], round_order: List[int], home_bits: List[int]):
        self.team_perm = team_perm
        self.round_order = round_order
        self.home_bits = home_bits

    def copy(self) -> "TTPGenome":
        return TTPGenome(self.team_perm[:], self.round_order[:], self.home_bits[:])

    def __repr__(self) -> str:
        return f"TTPGenome(teams={self.team_perm}, rounds={self.round_order}, bits={''.join(map(str, self.home_bits))})"


# --- problem -----------------------------------------------------------------
class TTP(Problem):
    """Fitness = -(total distance + penalty_weight * number of constraint breaks).

    repair=True applies a greedy repair to every genome before it is scored
    (Lamarckian: the repaired genome is kept).
    """

    def __init__(self, instance: TTPInstance, max_streak: int = 3,
                 penalty_weight: Optional[float] = None, repair: bool = False, repair_tries: int = 50):
        self.instance = instance
        self.n = instance.n
        self.slots = 2 * (self.n - 1)
        self.max_streak = max_streak
        self.repair_enabled = repair
        self.repair_tries = repair_tries
        # Default penalty: 4 x the longest distance. Flipping one venue changes two teams'
        # trips, and each change is bounded by a there-and-back of the longest leg.
        max_d = max(max(row) for row in instance.D)
        self.penalty_weight = penalty_weight if penalty_weight is not None else 4 * max_d

        first_half = circle_template(self.n)
        self.games = [g for rnd in first_half for g in rnd]     # game id -> (pos_a, pos_b)
        self.rounds: List[List[Tuple[int, bool]]] = []         # template round -> [(game id, reversed?)]
        gid = 0
        for rnd in first_half:
            self.rounds.append([(gid + i, False) for i in range(len(rnd))])
            gid += len(rnd)
        for r in range(self.n - 1):                            # second half: same games, venues reversed
            self.rounds.append([(g, True) for g, _ in self.rounds[r]])

        self.genome_length = self.n + self.slots + len(self.games)
        self.max_fitness = -instance.best_known if instance.best_known is not None else None

    # genome hooks used by the GA ---------------------------------------------
    def random_genome(self) -> TTPGenome:
        teams = list(range(self.n)); random.shuffle(teams)
        order = list(range(self.slots)); random.shuffle(order)
        bits = [random.randint(0, 1) for _ in self.games]
        return TTPGenome(teams, order, bits)

    def crossover(self, g1: TTPGenome, g2: TTPGenome) -> Tuple[TTPGenome, TTPGenome]:
        t1, t2 = order_crossover(g1.team_perm, g2.team_perm)
        r1, r2 = order_crossover(g1.round_order, g2.round_order)
        b1, b2 = uniform(g1.home_bits, g2.home_bits)
        return TTPGenome(t1, r1, b1), TTPGenome(t2, r2, b2)

    def mutate(self, g: TTPGenome, rate: float) -> None:
        """With probability `rate`, apply one TTSA-style move (in place):
        swap two teams, swap two rounds, or flip one game's venue."""
        if random.random() >= rate:
            return
        move = random.randrange(3)
        if move == 0:
            swap_two(g.team_perm)
        elif move == 1:
            swap_two(g.round_order)
        else:
            i = random.randrange(len(g.home_bits))
            g.home_bits[i] ^= 1

    # decoding and scoring ------------------------------------------------------
    def decode(self, g: TTPGenome) -> Tuple[List[List[int]], List[List[bool]]]:
        """Return opp[t][s] (opponent of team t in slot s) and home[t][s]."""
        n, S = self.n, self.slots
        opp = [[0] * S for _ in range(n)]
        home = [[False] * S for _ in range(n)]
        for s, r in enumerate(g.round_order):
            for gid, reversed_ in self.rounds[r]:
                pa, pb = self.games[gid]
                a, b = g.team_perm[pa], g.team_perm[pb]
                a_home = bool(g.home_bits[gid]) != reversed_
                opp[a][s], opp[b][s] = b, a
                home[a][s], home[b][s] = a_home, not a_home
        return opp, home

    def distance(self, opp, home) -> int:
        D = self.instance.D
        total = 0
        for t in range(self.n):
            here = t
            for s in range(self.slots):
                venue = t if home[t][s] else opp[t][s]
                total += D[here][venue]
                here = venue
            total += D[here][t]
        return total

    def violations(self, opp, home) -> Tuple[int, int]:
        """(AtMost breaks, NoRepeat breaks). A run of length L > max_streak counts L - max_streak;
        each pair meeting in consecutive rounds counts once."""
        atmost = norepeat = 0
        for t in range(self.n):
            run = 1
            for s in range(1, self.slots):
                if home[t][s] == home[t][s - 1]:
                    run += 1
                    if run > self.max_streak:
                        atmost += 1
                else:
                    run = 1
                if opp[t][s] == opp[t][s - 1]:
                    norepeat += 1
        return atmost, norepeat // 2

    def score(self, g: TTPGenome) -> Dict[str, float]:
        opp, home = self.decode(g)
        dist = self.distance(opp, home)
        atmost, norepeat = self.violations(opp, home)
        breaks = atmost + norepeat
        return {"distance": dist, "atmost": atmost, "norepeat": norepeat,
                "feasible": breaks == 0, "cost": dist + self.penalty_weight * breaks}

    def evaluate(self, g: TTPGenome) -> float:
        if self.repair_enabled:
            self.repair(g)
        return -self.score(g)["cost"]

    # repair ----------------------------------------------------------------
    def _breaks(self, g: TTPGenome) -> int:
        return sum(self.violations(*self.decode(g)))

    def repair(self, g: TTPGenome) -> None:
        """Greedy repair (in place): try random venue flips and round swaps,
        keeping any change that does not increase the number of breaks,
        until the schedule is feasible or `repair_tries` attempts are used."""
        breaks = self._breaks(g)
        for _ in range(self.repair_tries):
            if breaks == 0:
                return
            trial = g.copy()
            if random.random() < 0.5:
                i = random.randrange(len(trial.home_bits)); trial.home_bits[i] ^= 1
            else:
                swap_two(trial.round_order)
            b = self._breaks(trial)
            if b <= breaks:
                g.team_perm, g.round_order, g.home_bits = trial.team_perm, trial.round_order, trial.home_bits
                breaks = b
