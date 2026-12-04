# Wilcoxon rank-sum tests on final best feasible distance (plain GA vs others)

Two-sided, Holm-corrected across all 8 tests; verdict at alpha = 0.05. Runs with no feasible schedule rank last.

| instance | A | B | median_A | median_B | statistic | p | p_holm | verdict |
|---|---|---|---|---|---|---|---|---|
| CIRC10 | GA | GA-noX | 304.0 | 305.0 | -0.495 | 0.62 | 1 | no significant difference |
| CIRC10 | GA | HillClimber | 304.0 | 314.0 | -3.267 | 0.00109 | 0.00543 | GA better |
| CIRC8 | GA | GA-noX | 154.0 | 154.0 | 0.081 | 0.935 | 1 | no significant difference |
| CIRC8 | GA | HillClimber | 154.0 | 158.0 | -3.519 | 0.000434 | 0.0026 | GA better |
| NL10 | GA | GA-noX | 71357.5 | 71411.0 | -0.163 | 0.871 | 1 | no significant difference |
| NL10 | GA | HillClimber | 71357.5 | 74752.0 | -5.426 | 5.77e-08 | 4.04e-07 | GA better |
| NL8 | GA | GA-noX | 45043.0 | 45336.5 | -0.902 | 0.367 | 1 | no significant difference |
| NL8 | GA | HillClimber | 45043.0 | 46831.5 | -5.884 | 4e-09 | 3.2e-08 | GA better |
