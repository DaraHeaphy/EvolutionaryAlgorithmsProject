# Wilcoxon rank-sum tests on final best feasible distance (plain GA vs others)

Two-sided, Holm-corrected across all 32 tests; verdict at alpha = 0.05. Runs with no feasible schedule rank last.

| instance | A | B | median_A | median_B | statistic | p | p_holm | verdict |
|---|---|---|---|---|---|---|---|---|
| CIRC10 | GA | GA-noX | 304.0 | 305.0 | -0.421 | 0.673 | 1 | no significant difference |
| CIRC10 | GA | GA-repair | 304.0 | 304.0 | 0.68 | 0.496 | 1 | no significant difference |
| CIRC10 | GA | HillClimber | 304.0 | 314.0 | -3.23 | 0.00124 | 0.0253 | GA better |
| CIRC10 | GA | RandomSearch | 304.0 | 392.0 | -6.653 | 2.87e-11 | 9.19e-10 | GA better |
| CIRC6 | GA | GA-noX | 66.0 | 66.0 | 0.665 | 0.506 | 1 | no significant difference |
| CIRC6 | GA | GA-repair | 66.0 | 66.0 | 2.868 | 0.00413 | 0.0661 | no significant difference |
| CIRC6 | GA | HillClimber | 66.0 | 68.0 | -2.232 | 0.0256 | 0.358 | no significant difference |
| CIRC6 | GA | RandomSearch | 66.0 | 72.0 | -6.476 | 9.44e-11 | 2.46e-09 | GA better |
| CIRC8 | GA | GA-noX | 155.0 | 154.0 | 0.54 | 0.589 | 1 | no significant difference |
| CIRC8 | GA | GA-repair | 155.0 | 156.0 | -0.651 | 0.515 | 1 | no significant difference |
| CIRC8 | GA | HillClimber | 155.0 | 158.0 | -3.193 | 0.00141 | 0.0267 | GA better |
| CIRC8 | GA | RandomSearch | 155.0 | 184.0 | -6.653 | 2.87e-11 | 9.19e-10 | GA better |
| LOI10 | GA | GA-noX | 18205.0 | 18096.5 | 0.325 | 0.745 | 1 | no significant difference |
| LOI10 | GA | GA-repair | 18205.0 | 17903.0 | 3.238 | 0.0012 | 0.0253 | GA-repair better |
| LOI10 | GA | HillClimber | 18205.0 | 19104.5 | -5.396 | 6.8e-08 | 1.56e-06 | GA better |
| LOI10 | GA | RandomSearch | 18205.0 | 22550.5 | -6.653 | 2.87e-11 | 9.19e-10 | GA better |
| NL10 | GA | GA-noX | 71357.5 | 71411.0 | -0.163 | 0.871 | 1 | no significant difference |
| NL10 | GA | GA-repair | 71357.5 | 70155.5 | 2.986 | 0.00282 | 0.048 | GA-repair better |
| NL10 | GA | HillClimber | 71357.5 | 74752.0 | -5.426 | 5.77e-08 | 1.38e-06 | GA better |
| NL10 | GA | RandomSearch | 71357.5 | 87905.0 | -6.653 | 2.87e-11 | 9.19e-10 | GA better |
| NL4 | GA | GA-noX | 8276.0 | 8276.0 | 0.0 | 1 | 1 | no significant difference |
| NL4 | GA | GA-repair | 8276.0 | 8276.0 | 0.0 | 1 | 1 | no significant difference |
| NL4 | GA | HillClimber | 8276.0 | 8276.0 | -3.105 | 0.0019 | 0.0343 | GA better |
| NL4 | GA | RandomSearch | 8276.0 | 8276.0 | 0.0 | 1 | 1 | no significant difference |
| NL6 | GA | GA-noX | 24665.5 | 24872.0 | -2.292 | 0.0219 | 0.329 | no significant difference |
| NL6 | GA | GA-repair | 24665.5 | 24553.0 | 0.377 | 0.706 | 1 | no significant difference |
| NL6 | GA | HillClimber | 24665.5 | 25674.0 | -4.931 | 8.2e-07 | 1.8e-05 | GA better |
| NL6 | GA | RandomSearch | 24665.5 | 26380.0 | -6.638 | 3.18e-11 | 9.19e-10 | GA better |
| NL8 | GA | GA-noX | 45144.0 | 45336.5 | -0.68 | 0.496 | 1 | no significant difference |
| NL8 | GA | GA-repair | 45144.0 | 45037.5 | 0.177 | 0.859 | 1 | no significant difference |
| NL8 | GA | HillClimber | 45144.0 | 46831.5 | -5.869 | 4.37e-09 | 1.09e-07 | GA better |
| NL8 | GA | RandomSearch | 45144.0 | 51131.0 | -6.653 | 2.87e-11 | 9.19e-10 | GA better |
