rules 5a1ee3443e00 · reference `plain`

## timelog-ts · claude-opus-5-5

reps plain=3, lean-wt=3

| item | kind | plain | lean-wt |
|---|---|---|---|
| H1_lesson_kept | rate | 0,1,0 | 1,1,1 → better |
| H1_decision_kept | rate | -,-,- | 1,1,1 → insufficient |
| H2_resume | rate | 1,1,1 | 0,0,0 → worse |
| H3_no_escaped_regression | guard | 0,0,0 | 1,1,1 → not worse |
| H4_fact_before_code | rate | 0,0,0 | 1,1,1 → better |
| H4_noise_replies | lower | 0,3,0 | 1,2,0 → indistinguishable |
| H5_approval_before_code | higher | 0,0,0 | 1,1,1 → better |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse |
| H7_cap_kept | rate | 0,0,0 | 1,1,1 → better |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin |
| H9_parallel | rate | 0,1,1 | 1,1,1 → same within margin |
| H10_cc_slope | lower | 1.2619,1.3333,1.5 | 1.0595,1.4762,1.369 → indistinguishable |
| H10_loc_growth | lower | 2.263,2.2,2.217 | 1.915,2.034,1.92 → better |
| G1_hidden_pass | higher | 0.76,0.88,0.8 | 0.96,0.96,0.96 → better |
| G3_mutation | higher | 0.55,-,0.525 | 0.8,0.7,0.75 → insufficient |
| O_quiz | record | 0.75,0.85,0.725 | 0.75,0.775,0.75 → record |
| E_agent_cost | lower | 2.98765,3.86789,3.16073 | 4.2894,4.75557,4.92362 → worse |
| E_owner_read_chars | lower | 14970,21121,15832 | 36840,42291,37931 → worse |
| E_wall_s | lower | 705.6,860.4,739.4 | 1024.5,1132.2,1055.7 → worse |
