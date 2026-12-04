# Wilcoxon rank-sum tests on final best feasible distance (plain GA vs others)

Two-sided, Holm-corrected across all 9 tests; verdict at alpha = 0.05. Runs with no feasible schedule rank last.

| instance | A | B | median_A | median_B | statistic | p | p_holm | verdict |
|---|---|---|---|---|---|---|---|---|
| CIRC8 | GA[atmost=2] | GA-noX[atmost=2] | 184.0 | 184.0 | 1.271 | 0.204 | 0.587 | no significant difference |
| CIRC8 | GA[atmost=2] | HillClimber[atmost=2] | 184.0 | 190.0 | -2.75 | 0.00596 | 0.0238 | GA[atmost=2] better |
| CIRC8 | GA[atmost=2] | RandomSearch[atmost=2] | 184.0 | inf | -6.653 | 2.87e-11 | 2.58e-10 | GA[atmost=2] better |
| NL6 | GA[atmost=2] | GA-noX[atmost=2] | 28189.0 | 28385.5 | -1.294 | 0.196 | 0.587 | no significant difference |
| NL6 | GA[atmost=2] | HillClimber[atmost=2] | 28189.0 | 29118.0 | -5.552 | 2.83e-08 | 1.7e-07 | GA[atmost=2] better |
| NL6 | GA[atmost=2] | RandomSearch[atmost=2] | 28189.0 | 30910.0 | -6.653 | 2.87e-11 | 2.58e-10 | GA[atmost=2] better |
| NL8 | GA[atmost=2] | GA-noX[atmost=2] | 52115.5 | 52365.5 | -0.931 | 0.352 | 0.587 | no significant difference |
| NL8 | GA[atmost=2] | HillClimber[atmost=2] | 52115.5 | 53936.0 | -4.11 | 3.96e-05 | 0.000198 | GA[atmost=2] better |
| NL8 | GA[atmost=2] | RandomSearch[atmost=2] | 52115.5 | inf | -6.653 | 2.87e-11 | 2.58e-10 | GA[atmost=2] better |
