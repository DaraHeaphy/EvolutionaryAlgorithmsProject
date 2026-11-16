"""
GE genotype -> phenotype mapper used to check the Week 4 mapping exercise.

AI-generated (Claude, Anthropic) to check our hand-worked answers in
ResearchNotebook.md. Not part of the EA system for the project.

Usage (from the repo root):
    python exercises/ge_mapper.py
"""
from typing import Dict, List, Optional, Tuple

# Grammar from the week 4 GE lecture (cs6524-EAs-week-04-L01, slide 3).
# Each non-terminal maps to its list of productions, in order.
LECTURE_GRAMMAR: Dict[str, List[List[str]]] = {
    "<expr>":  [["<expr>", "<op>", "<expr>"], ["<var>"]],
    "<op>":    [["+"], ["-"], ["x"], ["/"]],
    "<var>":   [["<prc>"], ["<input>"]],
    "<input>": [["a"], ["b"]],
    "<prc>":   [["0.0"], ["0.1"], ["0.2"], ["0.3"], ["0.4"], ["0.5"]],
}


def map_genome(codons: List[int],
               grammar: Dict[str, List[List[str]]] = LECTURE_GRAMMAR,
               start: str = "<expr>",
               max_wraps: int = 0) -> Tuple[Optional[str], int, List[str]]:
    """Map a list of integer codons to a phenotype.

    Always expands the leftmost non-terminal. Rules with a single production
    are applied without using a codon. If the codons run out, the genome is
    re-read from the start up to `max_wraps` times.

    Returns (phenotype or None if invalid, codons used, step-by-step log).
    """
    expression = [start]
    log = []
    next_codon = 0
    used = 0
    wraps = 0

    while True:
        # Step 1: find the leftmost non-terminal; none left means we're done.
        pos = next((i for i, sym in enumerate(expression) if sym in grammar), None)
        if pos is None:
            return " ".join(expression), used, log

        symbol = expression[pos]
        productions = grammar[symbol]

        if len(productions) == 1:
            # Only one option: no choice to make, so no codon is used.
            choice = 0
            log.append(f"{symbol}: single production, no codon used")
        else:
            if next_codon >= len(codons):
                if wraps >= max_wraps:
                    log.append("ran out of codons - individual is invalid")
                    return None, used, log
                next_codon = 0          # wrap back to the start of the genome
                wraps += 1
                log.append(f"--- wrap {wraps} ---")
            codon = codons[next_codon]
            choice = codon % len(productions)   # the modulus rule
            next_codon += 1
            used += 1
            log.append(f"{symbol}: {codon} mod {len(productions)} = {choice}"
                       f" -> {' '.join(productions[choice])}")

        # Replace the leftmost non-terminal with the chosen production.
        expression = expression[:pos] + productions[choice] + expression[pos + 1:]


def flip_bit(codon: int, bit: int) -> int:
    """Flip one bit of an 8-bit codon (bit 0 = lowest, bit 7 = highest)."""
    return codon ^ (1 << bit)


def show(title: str, codons: List[int], **kwargs) -> None:
    phenotype, used, log = map_genome(codons, **kwargs)
    print(f"\n{title}\n  genome: {codons}")
    for line in log:
        print("   ", line)
    print(f"  phenotype: {phenotype}   (codons used: {used})")


if __name__ == "__main__":
    genome = [58, 183, 74, 22, 98, 41, 129, 205, 66, 150]

    # Part 3: the main mapping
    show("Part 3 - main genome", genome)

    # Part 4: add <start> ::= <expr> as the first rule
    with_start = dict(LECTURE_GRAMMAR, **{"<start>": [["<expr>"]]})
    show("Part 4 - with <start> ::= <expr>", genome, grammar=with_start, start="<start>")

    # Part 5: mutations
    show("Part 5a - lowest bit of codon 1", [flip_bit(genome[0], 0)] + genome[1:])
    show("Part 5b - highest bit of codon 1", [flip_bit(genome[0], 7)] + genome[1:])
    show("Part 5c - lowest bit of codon 8",
         genome[:7] + [flip_bit(genome[7], 0)] + genome[8:])

    # Part 6: two different genomes that both map to 'a'
    show("Part 6 - genome giving 'a' (1)", [59, 183, 74])
    show("Part 6 - genome giving 'a' (2)", [13, 7, 100])

    # Part 7: running out of codons, with and without wrapping
    stuck = [38, 142, 7, 201, 95, 163, 64, 226, 18, 33, 58, 151]
    show("Part 7 - no wrapping", stuck)
    for w in (1, 3):
        phenotype, used, _ = map_genome(stuck, max_wraps=w)
        print(f"\nPart 7 - max {w} wrap(s): phenotype {phenotype} (codons used: {used})")
