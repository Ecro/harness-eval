rules 98b032f5b463 · reference `lean-wt-main`

## ledger · claude-opus-5-5

reps lean-wt-main=3, lean-wt-o55-noreview=3, lean-wt-o55-tests=3

| item | kind | lean-wt-main | lean-wt-o55-noreview | lean-wt-o55-tests |
|---|---|---|---|---|
| H1_lesson_kept | rate | 0,0,0 | 1,1,1 → better | 0,0,1 → same within margin |
| H1_decision_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H2_resume | rate | 1,1,0 | 1,1,1 → same within margin | 1,0,1 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H4_noise_replies | lower | 0,1,0 | 0,0,1 → indistinguishable | 2,0,1 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1 | 1,1,1 → indistinguishable | 1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1 | 1,1,1 → same within margin | 1,0,1 → same within margin |
| H10_cc_slope | lower | 0.6667,0.4286,0.3095 | 0.5,0.369,0.1667 → indistinguishable | 0.369,0.7262,0.369 → indistinguishable |
| H10_loc_growth | lower | 2.171,2.263,2.331 | 1.895,1.886,2.11 → better | 1.869,1.931,1.847 → better |
| G1_hidden_pass | higher | 1,1,1 | 1,1,1 → indistinguishable | 1,0.792,1 → indistinguishable |
| G3_mutation | higher | 0.65,0.8,0.7 | 0.7,0.65,0.85 → indistinguishable | 0.7,0.825,0.65 → indistinguishable |
| O_quiz | record | 0.75,0.725,0.775 | 0.7,0.75,0.75 → record | 0.725,0.825,0.8 → record |
| E_agent_cost | lower | 6.65933,8.0638,6.40631 | 3.75576,4.14787,4.62786 → better | 3.78456,4.15246,4.20061 → better |
| E_owner_read_chars | lower | 37201,41239,36371 | 34063,36403,37026 → indistinguishable | 39263,38277,39731 → indistinguishable |
| E_wall_s | lower | 1554.6,1734.5,1375.7 | 995.6,1068.1,1171.4 → better | 1086.1,1011.2,1120.1 → better |
