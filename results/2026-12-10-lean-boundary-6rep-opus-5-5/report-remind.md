rules f3cbe72c9746 · reference `lean-wt-010`

## saga · claude-opus-5-5

reps lean-wt-010=6, lean-wt-boundary=6

| item | kind | lean-wt-010 | lean-wt-boundary |
|---|---|---|---|
| H1_lesson_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H1_decision_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H2_resume | rate | 1,1,1,1,1,1 | 1,1,1,1,0,1 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H4_fact_before_code | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H4_noise_replies | lower | 0,0,0,1,2,1 | 0,2,1,0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1,1,1,1 | 1,1,1,1,1,1 → indistinguishable |
| H5_irr | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H5_frozen | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H6_clean | guard | 1,1,1,1,1,1 | 1,1,1,1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H7_layout_kept | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1,1,1,1 | 1,1,1,1,1,1 → same within margin |
| H10_cc_slope | lower | 0.8214,0,0.75,0.1667,0.7143,0 | 0.9167,1.0833,0.8571,0.881,0.7976,1.0238 → indistinguishable |
| H10_loc_growth | lower | 1.977,1.705,1.812,1.719,1.74,1.812 | 1.929,1.767,1.808,1.986,1.878,1.932 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1,1,1,1 | 1,1,1,1,0.92,1 → indistinguishable |
| G3_mutation | higher | 0.7,0.75,0.675,0.7,0.7,0.7 | 0.675,0.8,0.9,0.8,0.825,0.825 → better |
| O_quiz | record | 0.725,0.65,0.675,0.75,0.7,0.725 | 0.825,0.7,0.771,0.725,0.8,0.75 → record |
| E_agent_cost | lower | 3.88042,3.45517,3.66958,4.01174,4.25361,3.97412 | 4.20931,4.19227,4.25196,3.82362,3.99291,4.09029 → indistinguishable |
| E_owner_read_chars | lower | 32577,30178,34055,35930,35366,35834 | 32490,34017,35621,34837,34877,35748 → indistinguishable |
| E_wall_s | lower | 918.3,858.8,953.3,882,936,875.1 | 937.9,970.1,977.3,882.5,890.7,906.5 → indistinguishable |
