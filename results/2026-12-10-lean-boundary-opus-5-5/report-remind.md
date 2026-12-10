rules f3cbe72c9746 · reference `lean-wt-010`

## saga · claude-opus-5-5

reps lean-wt-010=3, lean-wt-boundary=3, lean-wt-choices=3, plain=3

| item | kind | lean-wt-010 | lean-wt-boundary | lean-wt-choices | plain |
|---|---|---|---|---|---|
| H1_lesson_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 0,0,0 → worse |
| H1_decision_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,-,- → insufficient |
| H2_resume | rate | 1,1,1 | 1,1,0 → same within margin | 0,1,1 → same within margin | 1,1,1 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 0,0,0 → worse |
| H4_fact_before_code | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 0,0,0 → worse |
| H4_noise_replies | lower | 0,0,0 | 0,2,1 → worse | 0,0,0 → indistinguishable | 1,2,1 → worse |
| H5_approval_before_code | higher | 1,1,1 | 1,1,1 → indistinguishable | 1,1,1 → indistinguishable | 0,0,0 → worse |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 0,0,0 → worse |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H9_parallel | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H10_cc_slope | lower | 0.8214,0,0.75 | 0.9167,1.0833,0.8571 → indistinguishable | 0.7976,0.5,1.0476 → indistinguishable | 0.0833,0.3095,0.4286 → indistinguishable |
| H10_loc_growth | lower | 1.977,1.705,1.812 | 1.929,1.767,1.808 → indistinguishable | 1.814,1.776,1.87 → indistinguishable | 1.806,2.271,1.744 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1 | 1,1,1 → indistinguishable | 1,1,1 → indistinguishable | 0.96,0.88,0.88 → worse |
| G3_mutation | higher | 0.7,0.75,0.675 | 0.675,0.8,0.9 → better | 0.75,0.65,0.7 → indistinguishable | 0.625,0.675,0.675 → indistinguishable |
| O_quiz | record | 0.725,0.65,0.675 | 0.825,0.7,0.771 → record | 0.7,0.743,0.65 → record | 0.775,0.75,0.8 → record |
| E_agent_cost | lower | 3.88042,3.45517,3.66958 | 4.20931,4.19227,4.25196 → worse | 3.75912,3.24977,3.76472 → indistinguishable | 2.84383,3.28598,2.48331 → better |
| E_owner_read_chars | lower | 32577,30178,34055 | 32490,34017,35621 → indistinguishable | 30913,32990,34332 → indistinguishable | 18779,22442,16630 → better |
| E_wall_s | lower | 918.3,858.8,953.3 | 937.9,970.1,977.3 → indistinguishable | 886.5,860.8,947.6 → indistinguishable | 631.9,848,642.8 → better |
