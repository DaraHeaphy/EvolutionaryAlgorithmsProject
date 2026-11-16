# Context-free grammar in BNF, loaded from text or a .bnf file
import re
from pathlib import Path
from typing import Dict, List

# A production is the list of symbols on one side of a "|", e.g. ["<expr>", "<op>", "<expr>"]
Production = List[str]

NON_TERMINAL = re.compile(r"<[^<>\s]+>")


class Grammar:
    """Rules of a context-free grammar, one per line: <lhs> ::= option | option"""

    def __init__(self, rules: Dict[str, List[Production]], start: str):
        self.rules = rules
        self.start = start
        self._check()

    @classmethod
    def from_text(cls, text: str) -> "Grammar":
        rules: Dict[str, List[Production]] = {}
        start = None
        for line_no, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):    # skip blank lines and comments
                continue
            if "::=" not in line:
                raise ValueError(f"Line {line_no}: expected '::=' in {line!r}")
            lhs, rhs = (part.strip() for part in line.split("::=", 1))
            if not NON_TERMINAL.fullmatch(lhs):
                raise ValueError(f"Line {line_no}: left-hand side {lhs!r} is not a <non-terminal>")
            if lhs in rules:
                raise ValueError(f"Line {line_no}: rule for {lhs} defined twice")
            # options are split on "|", symbols within an option on spaces
            productions = [option.split() for option in rhs.split("|")]
            if any(not p for p in productions):
                raise ValueError(f"Line {line_no}: empty production in rule for {lhs}")
            rules[lhs] = productions
            if start is None:
                start = lhs    # start symbol = LHS of the first rule (slide 6)
        if start is None:
            raise ValueError("Grammar has no rules")
        return cls(rules, start)

    @classmethod
    def from_file(cls, path) -> "Grammar":
        return cls.from_text(Path(path).read_text())

    def is_non_terminal(self, symbol: str) -> bool:
        return symbol in self.rules

    def _check(self) -> None:
        # Every <symbol> used in a production must have its own rule,
        # otherwise mapping would get stuck on it.
        for lhs, productions in self.rules.items():
            for production in productions:
                for symbol in production:
                    if NON_TERMINAL.fullmatch(symbol) and symbol not in self.rules:
                        raise ValueError(f"{symbol} is used in the rule for {lhs} but has no rule")

    def __repr__(self) -> str:
        lines = [f"{lhs} ::= " + " | ".join(" ".join(p) for p in prods)
                 for lhs, prods in self.rules.items()]
        return "\n".join(lines)
