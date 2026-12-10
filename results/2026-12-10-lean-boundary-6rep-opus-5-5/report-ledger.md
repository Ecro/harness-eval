rules f3cbe72c9746 · reference `lean-wt-010`

## ledger · claude-opus-5-5

reps lean-wt-010=6, lean-wt-boundary=6

| item | kind | lean-wt-010 | lean-wt-boundary |
|---|---|---|---|
| H1_lesson_kept | rate | 1,1,0,1,0,0 | 1,1,1,1,0,1 → better |
| H1_decision_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H2_resume | rate | 1,1,1,1,1,1 | 1,1,0,1,0,1 → worse |
| H3_no_escaped_regression | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H4_noise_replies | lower | 1,1,2,0,0,2 | 0,2,0,0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1,0.857143,1,1 | 1,1,1,1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H5_frozen | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H6_clean | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1,1,1,1 | 1,1,0,1,1,1 → same within margin |
| H10_cc_slope | lower | 0.2857,0.4524,0.5,0.4524,0.3095,0.25 | 0.2857,0.369,0.5476,0.25,0.369,0.369 → indistinguishable |
| H10_loc_growth | lower | 1.796,1.797,1.931,1.837,1.954,1.904 | 2.004,1.886,2.063,2.108,2.034,1.966 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1,1,1,1 | 1,1,0.833,1,0.958,1 → indistinguishable |
| G3_mutation | higher | 0.775,0.75,0.775,0.775,0.75,0.65 | 0.825,0.775,0.875,0.7,0.825,0.725 → indistinguishable |
| O_quiz | record | 0.7,0.75,0.775,0.7,0.775,0.775 | 0.675,0.65,0.75,0.725,0.75,0.725 → record |
| E_agent_cost | lower | 3.93694,4.21255,4.82744,4.21498,3.95891,4.17509 | 4.15464,4.34504,3.97543,4.42732,4.91946,4.13935 → indistinguishable |
| E_owner_read_chars | lower | 35922,40867,38565,34851,38822,37228 | 39930,40121,38413,35707,39543,37184 → indistinguishable |
| E_wall_s | lower | 1054.3,1159.9,1195.6,966.4,1093.4,1124.2 | 1000.2,1051.4,1064.2,1130.4,1243.2,1140.6 → indistinguishable |
