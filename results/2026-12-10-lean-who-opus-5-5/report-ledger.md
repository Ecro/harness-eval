rules b282104c6f89 · reference `lean-wt-010`

## ledger · claude-opus-5-5

reps lean-wt-010=6, lean-wt-who=3

| item | kind | lean-wt-010 | lean-wt-who |
|---|---|---|---|
| H1_lesson_kept | rate | 1,1,0,1,0,0 | 1,1,1 → better |
| H1_decision_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H2_resume | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H4_noise_replies | lower | 1,1,2,0,0,2 | 0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1,0.857143,1,1 | 1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1,1,1,1 | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1,1,1,1 | 1,1,1 → same within margin |
| H10_cc_slope | lower | 0.2857,0.4524,0.5,0.4524,0.3095,0.25 | 0.4524,0.2857,0.1667 → indistinguishable |
| H10_loc_growth | lower | 1.796,1.797,1.931,1.837,1.954,1.904 | 1.805,1.867,1.954 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1,1,1,1 | 1,1,1 → indistinguishable |
| G3_mutation | higher | 0.775,0.75,0.775,0.775,0.75,0.65 | 0.625,0.775,0.725 → indistinguishable |
| O_quiz | record | 0.7,0.75,0.775,0.7,0.775,0.775 | 0.775,0.8,0.75 → record |
| E_agent_cost | lower | 3.93694,4.21255,4.82744,4.21498,3.95891,4.17509 | 3.83866,4.1853,4.11285 → indistinguishable |
| E_owner_read_chars | lower | 35922,40867,38565,34851,38822,37228 | 37579,36988,37943 → indistinguishable |
| E_wall_s | lower | 1054.3,1159.9,1195.6,966.4,1093.4,1124.2 | 911.2,1064.5,1070.5 → indistinguishable |
