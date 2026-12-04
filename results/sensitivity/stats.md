# Wilcoxon rank-sum tests on final best feasible distance (plain GA vs others)

Two-sided, Holm-corrected across all 6 tests; verdict at alpha = 0.05. Runs with no feasible schedule rank last.

| instance | A | B | median_A | median_B | statistic | p | p_holm | verdict |
|---|---|---|---|---|---|---|---|---|
| NL8 | GA | GA[mut0.25] | 45144.0 | 46670.5 | -5.367 | 8.02e-08 | 4.81e-07 | GA better |
| NL8 | GA | GA[mut0.5] | 45144.0 | 46372.0 | -4.82 | 1.44e-06 | 7.19e-06 | GA better |
| NL8 | GA | GA[pen16] | 45144.0 | 45015.5 | -0.266 | 0.79 | 1 | no significant difference |
| NL8 | GA | GA[pen1] | 45144.0 | 45020.5 | 0.163 | 0.871 | 1 | no significant difference |
| NL8 | GA | GA[pop200] | 45144.0 | 44923.5 | 1.057 | 0.29 | 1 | no significant difference |
| NL8 | GA | GA[pop50] | 45144.0 | 45318.0 | -1.079 | 0.28 | 1 | no significant difference |
