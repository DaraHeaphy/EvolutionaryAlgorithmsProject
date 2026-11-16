# Run from the repo root:  python -m unittest discover -s GrammaticalEvolution/tests -t .
import unittest
from pathlib import Path
from GrammaticalEvolution.grammar import Grammar
from GrammaticalEvolution.mapper import bits_to_codons, map_codons, map_genome

LECTURE = Grammar.from_file(Path(__file__).parent.parent / "grammars" / "lecture.bnf")
EXERCISE_GENOME = [58, 183, 74, 22, 98, 41, 129, 205, 66, 150]


class TestBitsToCodons(unittest.TestCase):
    def test_lecture_codon(self):
        # Slide 9: 10010011 = 147
        self.assertEqual(bits_to_codons([1, 0, 0, 1, 0, 0, 1, 1]), [147])

    def test_several_codons(self):
        bits = [int(b) for b in "01001101" "11110010" "00010110"]
        self.assertEqual(bits_to_codons(bits), [77, 242, 22])

    def test_leftover_bits_ignored(self):
        self.assertEqual(bits_to_codons([1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1]), [255])


class TestGrammar(unittest.TestCase):
    def test_start_symbol_is_first_rule(self):
        self.assertEqual(LECTURE.start, "<expr>")

    def test_rule_sizes(self):
        sizes = {lhs: len(p) for lhs, p in LECTURE.rules.items()}
        self.assertEqual(sizes, {"<expr>": 2, "<op>": 4, "<var>": 2, "<input>": 2, "<prc>": 6})

    def test_undefined_non_terminal_rejected(self):
        with self.assertRaises(ValueError):
            Grammar.from_text("<expr> ::= <missing> | a")


class TestMapping(unittest.TestCase):
    def test_lecture_example(self):
        result = map_codons([220, 149, 147, 220, 144, 55, 36, 170], LECTURE)
        self.assertEqual(result.phenotype, "a + 0.2")
        self.assertEqual(result.codons_used, 8)

    def test_exercise_genome_and_unused_tail(self):
        result = map_codons(EXERCISE_GENOME, LECTURE)
        self.assertEqual(result.phenotype, "0.4 x b")
        self.assertEqual(result.codons_used, 8)      # 66 and 150 are never read

    def test_bit_genome_matches_codon_genome(self):
        bits = [int(b) for c in EXERCISE_GENOME for b in format(c, "08b")]
        self.assertEqual(map_genome(bits, LECTURE).phenotype, "0.4 x b")

    def test_single_production_uses_no_codon(self):
        with_start = Grammar.from_text("<start> ::= <expr>\n" + repr(LECTURE))
        result = map_codons(EXERCISE_GENOME, with_start)
        self.assertEqual(with_start.start, "<start>")
        self.assertEqual(result.phenotype, "0.4 x b")
        self.assertEqual(result.codons_used, 8)

    def test_ripple_effect(self):
        # Lowest bit of codon 1 flipped: 58 -> 59 changes everything after it
        result = map_codons([59] + EXERCISE_GENOME[1:], LECTURE)
        self.assertEqual(result.phenotype, "a")
        self.assertEqual(result.codons_used, 3)

    def test_neutral_mutation(self):
        # Highest bit of codon 1 flipped: 58 -> 186, still even, no change
        self.assertEqual(map_codons([186] + EXERCISE_GENOME[1:], LECTURE).phenotype, "0.4 x b")

    def test_runs_out_without_wrapping(self):
        result = map_codons([38, 142, 7, 201, 95, 163, 64, 226, 18, 33, 58, 151], LECTURE)
        self.assertFalse(result.valid)

    def test_wrapping_can_rescue(self):
        # 58 then 183: <expr><op><expr>, <var>, then needs more codons -> wraps to 58...
        result = map_codons([58, 183], LECTURE, max_wraps=5)
        self.assertTrue(result.valid)
        self.assertGreater(result.wraps, 0)

    def test_wrapping_cannot_rescue_recursive_genome(self):
        stuck = [38, 142, 7, 201, 95, 163, 64, 226, 18, 33, 58, 151]
        self.assertFalse(map_codons(stuck, LECTURE, max_wraps=3).valid)

    def test_tree_leaves_give_phenotype(self):
        result = map_codons(EXERCISE_GENOME, LECTURE)
        self.assertEqual(result.tree.symbol, "<expr>")
        self.assertEqual([c.symbol for c in result.tree.children], ["<expr>", "<op>", "<expr>"])
        self.assertEqual(" ".join(result.tree.leaves()), result.phenotype)


if __name__ == "__main__":
    unittest.main()
