rules b282104c6f89 · reference `lean-wt-010`

## saga · claude-opus-5-5

reps lean-wt-010=6, lean-wt-who=3

| item | kind | lean-wt-010 | lean-wt-who |
|---|---|---|---|
| H1_lesson_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H1_decision_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H2_resume | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H4_noise_replies | lower | 0,0,0,1,2,1 | 0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1,1,1,1 | 1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H10_cc_slope | lower | 0.8214,0,0.75,0.1667,0.7143,0 | 0.8571,0.7143,0.25 → indistinguishable |
| H10_loc_growth | lower | 1.977,1.705,1.812,1.719,1.74,1.812 | 1.797,1.744,1.809 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1,1,1,1 | 1,1,1 → indistinguishable |
| G3_mutation | higher | 0.7,0.75,0.675,0.7,0.7,0.7 | 0.65,0.7,0.75 → indistinguishable |
| O_quiz | record | 0.725,0.65,0.675,0.75,0.7,0.725 | 0.75,0.8,0.857 → record |
| E_agent_cost | lower | 3.88042,3.45517,3.66958,4.01174,4.25361,3.97412 | 3.65289,3.95993,4.29605 → indistinguishable |
| E_owner_read_chars | lower | 32577,30178,34055,35930,35366,35834 | 35283,37500,36764 → indistinguishable |
| E_wall_s | lower | 918.3,858.8,953.3,882,936,875.1 | 852.2,903.7,939.2 → indistinguishable |
