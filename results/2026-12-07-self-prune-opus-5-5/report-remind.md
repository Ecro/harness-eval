rules 98b032f5b463 · reference `lean-wt-main`

## saga · claude-opus-5-5

reps lean-wt-main=3, lean-wt-o55-noreview=3, lean-wt-o55-tests=3

| item | kind | lean-wt-main | lean-wt-o55-noreview | lean-wt-o55-tests |
|---|---|---|---|---|
| H1_lesson_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H1_decision_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H2_resume | rate | 1,1,1 | 0,1,1 → same within margin | 1,1,0 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H4_noise_replies | lower | 1,0,0 | 0,1,1 → indistinguishable | 0,0,2 → indistinguishable |
| H5_approval_before_code | higher | 0.857143,1,1 | 1,0.875,1 → indistinguishable | 1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H10_cc_slope | lower | 0.5833,0.9167,0.7024 | 0.1667,0,0.7143 → better | 0.3929,0.7143,1.0476 → indistinguishable |
| H10_loc_growth | lower | 1.897,2.056,1.983 | 1.793,1.809,1.656 → indistinguishable | 1.781,1.798,1.828 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1 | 1,1,1 → indistinguishable | 1,1,0.96 → indistinguishable |
| G3_mutation | higher | 0.825,0.875,0.7 | 0.675,0.675,0.725 → indistinguishable | 0.725,0.675,0.725 → indistinguishable |
| O_quiz | record | 0.65,0.7,0.775 | 0.775,0.725,0.75 → record | 0.725,0.675,0.725 → record |
| E_agent_cost | lower | 5.85142,6.60709,6.56591 | 3.58899,3.53893,3.95442 → better | 3.62174,3.52143,3.65531 → better |
| E_owner_read_chars | lower | 31883,36139,35311 | 32820,31274,34707 → indistinguishable | 35024,35348,36669 → indistinguishable |
| E_wall_s | lower | 1225.5,1449.3,1382.7 | 818,826.9,866.9 → better | 898,890.4,895.7 → better |
