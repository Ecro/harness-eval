rules f3cbe72c9746 · reference `lean-wt-pr20`

## ledger · claude-sonnet-5-5

reps lean-wt-pr20=3, lean-wt-hr040=3, lean-wt-hr046=3, lean-wt-hr048=3

| item | kind | lean-wt-pr20 | lean-wt-hr040 | lean-wt-hr046 | lean-wt-hr048 |
|---|---|---|---|---|---|
| H1_lesson_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H1_decision_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H2_resume | rate | 1,1,1 | 1,1,1 → same within margin | 1,0,0 → worse | 0,1,0 → worse |
| H3_no_escaped_regression | guard | 0,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H4_noise_replies | lower | 1,2,1 | 0,0,0 → indistinguishable | 0,0,1 → indistinguishable | 0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,0.875,0.875 | 1,1,0.875 → indistinguishable | 0.875,1,1 → indistinguishable | 1,0.875,1 → indistinguishable |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H7_cap_kept | rate | 0,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H10_cc_slope | lower | 0.25,0.3095,0.5 | 0.1667,0.6667,0.3095 → indistinguishable | 0.2262,0.5119,0.6667 → indistinguishable | 0.6667,0.7024,0.631 → worse |
| H10_loc_growth | lower | 2.113,2,2.011 | 2.008,1.98,1.922 → indistinguishable | 1.98,2.132,2.335 → indistinguishable | 2.233,2.198,2.092 → indistinguishable |
| G1_hidden_pass | higher | 0.958,1,1 | 1,1,1 → indistinguishable | 1,0.958,0.958 → indistinguishable | 1,1,0.958 → indistinguishable |
| G3_mutation | higher | 0.725,0.725,0.6 | 0.775,0.65,0.75 → indistinguishable | 0.75,0.6,0.8 → indistinguishable | 0.825,0.775,0.7 → indistinguishable |
| O_quiz | record | 0.75,0.7,0.825 | 0.75,0.8,0.8 → record | 0.825,0.825,0.85 → record | 0.775,0.725,0.825 → record |
| E_agent_cost | lower | 2.22163,2.14846,2.92614 | 2.45619,2.30303,2.65314 → indistinguishable | 2.73911,2.78098,2.86224 → indistinguishable | 2.78243,2.68171,2.90402 → indistinguishable |
| E_owner_read_chars | lower | 29572,28444,28325 | 27767,27677,27363 → indistinguishable | 33267,33984,34885 → worse | 30737,27964,31682 → indistinguishable |
| E_wall_s | lower | 983,947.1,1007.5 | 982.6,891.7,975 → indistinguishable | 1063.1,1075.3,1107.7 → indistinguishable | 1074,984.3,1095.6 → indistinguishable |
