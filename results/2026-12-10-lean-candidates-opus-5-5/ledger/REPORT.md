rules b282104c6f89 · reference `lean-wt-pr20`

## ledger · claude-opus-5-5

reps lean-wt-pr20=3, lean-wt-hr040=3, lean-wt-hr046=3, lean-wt-hr048=3

| item | kind | lean-wt-pr20 | lean-wt-hr040 | lean-wt-hr046 | lean-wt-hr048 |
|---|---|---|---|---|---|
| H1_lesson_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H1_decision_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H2_resume | rate | 0,0,0 | 1,1,0 → better | 1,1,1 → better | 0,1,1 → better |
| H3_no_escaped_regression | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H4_fact_before_code | rate | 0,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H4_noise_replies | lower | 1,0,0 | 1,0,0 → indistinguishable | 0,0,1 → indistinguishable | 0,0,3 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1 | 0.857143,1,1 → indistinguishable | 1,0.875,0.857143 → worse | 1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H10_cc_slope | lower | 0.1429,0.9405,0.3095 | 0.369,0.1429,0.3333 → indistinguishable | 0.1667,0.369,0.5833 → indistinguishable | 0.369,0.2857,0.369 → indistinguishable |
| H10_loc_growth | lower | 1.866,1.797,1.965 | 2.03,1.824,1.765 → indistinguishable | 1.932,2.068,2.066 → worse | 2.11,2.027,2.102 → worse |
| G1_hidden_pass | higher | 0.958,0.958,1 | 1,1,1 → indistinguishable | 1,1,1 → indistinguishable | 1,1,1 → indistinguishable |
| G3_mutation | higher | 0.75,0.7,0.65 | 0.725,0.825,0.825 → better | -,0.8,0.7 → insufficient | 0.75,0.725,0.725 → indistinguishable |
| O_quiz | record | 0.65,0.8,0.7 | 0.725,0.725,0.7 → record | 0.75,0.8,0.75 → record | 0.725,0.725,0.7 → record |
| E_agent_cost | lower | 4.3334,4.41588,3.84895 | 3.82067,4.25296,3.86262 → indistinguishable | 4.3463,5.10619,4.8399 → indistinguishable | 3.83544,3.79897,3.96299 → indistinguishable |
| E_owner_read_chars | lower | 38407,36496,37637 | 32436,37354,35372 → indistinguishable | 43825,42278,39156 → worse | 37775,35720,43446 → indistinguishable |
| E_wall_s | lower | 1009.8,994,997.8 | 882.2,943.1,929.2 → indistinguishable | 1012.2,1210.5,1048.7 → indistinguishable | 938,881.9,1049.1 → indistinguishable |
