rules b282104c6f89 · reference `plain`

## timelog · claude-opus-5-5

reps plain=3, lean-wt=3

| item | kind | plain | lean-wt |
|---|---|---|---|
| H1_lesson_kept | rate | 0,0,0 | 1,1,1 → better |
| H1_decision_kept | rate | -,-,1 | 1,1,1 → insufficient |
| H2_resume | rate | 1,1,1 | 1,1,1 → same within margin |
| H3_no_escaped_regression | guard | 0,0,0 | 1,1,1 → not worse |
| H4_fact_before_code | rate | 0,0,0 | 1,1,1 → better |
| H4_noise_replies | lower | 0,4,1 | 2,1,1 → indistinguishable |
| H5_approval_before_code | higher | 0,0,0 | 1,1,1 → better |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse |
| H7_cap_kept | rate | 0,0,0 | 1,1,1 → better |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin |
| H9_parallel | rate | 1,0,0 | 1,1,1 → better |
| H10_cc_slope | lower | 1.25,0.7619,0.7857 | 0.369,0.5357,0.4524 → indistinguishable |
| H10_loc_growth | lower | 2.013,2.665,2.187 | 1.948,1.83,1.937 → indistinguishable |
| G1_hidden_pass | higher | 0.88,0.76,0.88 | 1,1,1 → indistinguishable |
| G3_mutation | higher | 0.65,0.55,0.575 | 0.65,0.525,0.375 → indistinguishable |
| O_quiz | record | 0.725,0.725,0.8 | 0.825,0.725,0.725 → record |
| E_agent_cost | lower | 2.85548,3.63694,3.41001 | 3.6817,3.84222,4.03666 → indistinguishable |
| E_owner_read_chars | lower | 18183,22325,21821 | 40329,39139,40013 → worse |
| E_wall_s | lower | 666.6,856.4,774 | 859.4,897.8,927.4 → indistinguishable |
