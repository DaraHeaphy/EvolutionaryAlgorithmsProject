from pathlib import Path
from GrammaticalEvolution.grammar import Grammar
from GrammaticalEvolution.mapper import map_codons, map_genome

GRAMMAR_FILE = Path(__file__).parent / "grammars" / "lecture.bnf"


def show(title, result):
    print(f"\n=== {title} ===")
    for step in result.steps:
        print("  ", step)
    print("phenotype:", result.phenotype, f"| codons used: {result.codons_used}")


if __name__ == "__main__":
    grammar = Grammar.from_file(GRAMMAR_FILE)
    print("Grammar (start symbol", grammar.start + "):")
    print(grammar)

    # Lecture example (slide 10): 220 149 147 220 144 55 36 170 -> a + 0.2
    show("Lecture example", map_codons([220, 149, 147, 220, 144, 55, 36, 170], grammar))

    # Same idea starting from bits: 00111010 = 58, 10110111 = 183, ...
    bits = [int(b) for b in "00111010" "10110111" "01001010" "00010110"
                            "01100010" "00101001" "10000001" "11001101"]
    result = map_genome(bits, grammar)
    show("From a bit-string genome", result)
    print("\nDerivation tree:")
    print(result.tree.pretty())
