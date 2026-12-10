rules f3cbe72c9746 · reference `lean-wt-010`

## ledger · claude-opus-5-5

reps lean-wt-010=3, lean-wt-boundary=3, lean-wt-choices=3, plain=3

| item | kind | lean-wt-010 | lean-wt-boundary | lean-wt-choices | plain |
|---|---|---|---|---|---|
| H1_lesson_kept | rate | 1,1,0 | 1,1,1 → same within margin | 1,1,1 → same within margin | 0,0,0 → worse |
| H1_decision_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H2_resume | rate | 1,1,1 | 1,1,0 → same within margin | 1,1,1 → same within margin | 1,1,1 → same within margin |
| H3_no_escaped_regression | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 0,0,0 → worse |
| H4_fact_before_code | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 0,0,0 → worse |
| H4_noise_replies | lower | 1,1,2 | 0,2,0 → indistinguishable | 0,0,1 → indistinguishable | 2,1,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1 | 1,1,1 → indistinguishable | 1,1,1 → indistinguishable | 0,0,0 → worse |
| H5_irr | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse | 1,1,1 → not worse |
| H7_cap_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 0,0,0 → worse |
| H7_layout_kept | rate | 1,1,1 | 1,1,1 → same within margin | 1,1,1 → same within margin | 1,0,0 → worse |
| H9_parallel | rate | 1,1,1 | 1,1,0 → same within margin | 1,1,1 → same within margin | 0,1,0 → worse |
| H10_cc_slope | lower | 0.2857,0.4524,0.5 | 0.2857,0.369,0.5476 → indistinguishable | 0.5833,0.5476,0.369 → indistinguishable | 0.7381,0.3095,0.4167 → indistinguishable |
| H10_loc_growth | lower | 1.796,1.797,1.931 | 2.004,1.886,2.063 → worse | 2.034,1.889,1.97 → indistinguishable | 2.059,1.873,2.034 → worse |
| G1_hidden_pass | higher | 1,1,1 | 1,1,0.833 → indistinguishable | 1,1,1 → indistinguishable | 0.917,0.917,0.875 → indistinguishable |
| G3_mutation | higher | 0.775,0.75,0.775 | 0.825,0.775,0.875 → indistinguishable | 0.65,0.825,0.75 → indistinguishable | 0.75,0.75,0.575 → indistinguishable |
| O_quiz | record | 0.7,0.75,0.775 | 0.675,0.65,0.75 → record | 0.7,0.75,0.9 → record | 0.65,0.75,0.7 → record |
| E_agent_cost | lower | 3.93694,4.21255,4.82744 | 4.15464,4.34504,3.97543 → indistinguishable | 3.91687,4.14977,4.13237 → indistinguishable | 2.95112,2.60302,2.86811 → better |
| E_owner_read_chars | lower | 35922,40867,38565 | 39930,40121,38413 → indistinguishable | 37483,38587,40426 → indistinguishable | 19583,16126,15175 → better |
| E_wall_s | lower | 1054.3,1159.9,1195.6 | 1000.2,1051.4,1064.2 → indistinguishable | 1197.7,1324.8,1240 → indistinguishable | 787.3,773.2,835.8 → better |
