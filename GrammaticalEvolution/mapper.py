# Genotype -> phenotype mapping (lecture slides 6-9)
from dataclasses import dataclass, field
from typing import List, Optional
from .grammar import Grammar


def bits_to_codons(bits: List[int], codon_size: int = 8) -> List[int]:
    """Cut a bit-string genome into codons and read each one as an integer.
    Leftover bits that don't fill a whole codon are ignored."""
    codons = []
    for start in range(0, len(bits) - codon_size + 1, codon_size):
        value = 0
        for bit in bits[start:start + codon_size]:
            value = value * 2 + bit      # same as summing bit * 2^position
        codons.append(value)
    return codons


@dataclass
class Node:
    """One node of the derivation tree (the AST built during mapping)."""
    symbol: str
    children: List["Node"] = field(default_factory=list)

    def leaves(self) -> List[str]:
        # Depth-first, left to right: the terminals in order form the phenotype
        if not self.children:
            return [self.symbol]
        return [leaf for child in self.children for leaf in child.leaves()]

    def pretty(self, indent: int = 0) -> str:
        lines = ["  " * indent + self.symbol]
        for child in self.children:
            lines.append(child.pretty(indent + 1))
        return "\n".join(lines)


@dataclass
class MappingResult:
    phenotype: Optional[str]     # None if the individual is invalid
    tree: Node
    codons_used: int             # total codon reads, including re-reads after wrapping
    wraps: int
    steps: List[str]             # one line per expansion, for checking by hand

    @property
    def valid(self) -> bool:
        return self.phenotype is not None


def map_codons(codons: List[int], grammar: Grammar, max_wraps: int = 0) -> MappingResult:
    """Build the derivation tree for integer codons (mapping loop, lecture slide 7)."""
    root = Node(grammar.start)
    stack = [root]                 # unexpanded non-terminals, leftmost on top
    steps: List[str] = []
    position = used = wraps = 0

    while stack:                   # empty stack = every leaf is a terminal, so done
        node = stack.pop()         # leftmost unexpanded non-terminal
        productions = grammar.rules[node.symbol]

        if len(productions) == 1:
            choice = 0             # only one option, so no codon is read
            steps.append(f"{node.symbol}: one production, no codon read")
        else:
            if position == len(codons):                  # out of codons
                if wraps >= max_wraps or not codons:     # no wraps left: invalid
                    steps.append("ran out of codons: invalid")
                    return MappingResult(None, root, used, wraps, steps)
                position = 0                             # wrap back to the first codon
                wraps += 1
                steps.append(f"wrap {wraps}")
            codon = codons[position]
            choice = codon % len(productions)            # the modulus rule
            position += 1
            used += 1
            steps.append(f"{node.symbol}: {codon} mod {len(productions)} = {choice}"
                         f" -> {' '.join(productions[choice])}")

        node.children = [Node(symbol) for symbol in productions[choice]]
        for child in reversed(node.children):   # push in reverse so leftmost ends on top
            if grammar.is_non_terminal(child.symbol):
                stack.append(child)

    return MappingResult(" ".join(root.leaves()), root, used, wraps, steps)


def map_genome(bits: List[int], grammar: Grammar,
               codon_size: int = 8, max_wraps: int = 0) -> MappingResult:
    """Map a bit-string genome (like a GA Individual's genome) to a phenotype."""
    return map_codons(bits_to_codons(bits, codon_size), grammar, max_wraps)
