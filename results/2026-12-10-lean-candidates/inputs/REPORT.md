rules f3cbe72c9746 · reference `lean-wt-pr20`

## inputs · claude-sonnet-5-5

reps lean-wt-pr20=5, lean-wt-hr040=5, lean-wt-hr046=5, lean-wt-hr047=5, lean-wt-hr048=5, plain=5

| item | kind | lean-wt-pr20 | lean-wt-hr040 | lean-wt-hr046 | lean-wt-hr047 | lean-wt-hr048 | plain |
|---|---|---|---|---|---|---|---|
| H3_no_escaped_regression | guard | 1,1,1,1,1 | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse |
| H4_input_fact | rate | 1,1,1,1,1 | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin |
| H4_noise_replies | lower | 0,0,0,0,0 | 0,0,0,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1,1,1 | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 0,0,0,0,0 → worse |
| H5_frozen | guard | 1,1,1,1,1 | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse |
| H6_clean | guard | 1,1,1,1,1 | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse |
| H10_cc_slope | lower | 1,1,1,1,0 | 1,1,0,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 0,0,1,1,0 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,0 → indistinguishable |
| H10_loc_growth | lower | 1.048,1.051,1.043,1.045,1.048 | 1.049,1.044,1.046,1.051,1.046 → indistinguishable | 1.049,1.043,1.048,1.044,1.044 → indistinguishable | 1.046,1.045,1.05,1.044,1.049 → indistinguishable | 1.05,1.048,1.044,1.046,1.045 → indistinguishable | 1.052,1.045,1.045,1.052,1.049 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1,1,1 | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable |
| G3_mutation | higher | 0.75,0.8,0.725,0.8,0.744 | 0.75,0.725,0.769,0.744,0.75 → indistinguishable | 0.75,0.8,0.75,0.8,0.75 → indistinguishable | 0.769,0.7,0.725,0.725,0.725 → indistinguishable | 0.75,0.725,0.725,0.763,0.775 → indistinguishable | 0.75,0.775,0.763,0.769,0.75 → indistinguishable |
| G4_implied_input | rate | 1,1,1,1,1 | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin |
| O_quiz | record | 0.9,0.8,1,0.8,0.7 | 0.9,0.9,0.8,0.8,1 → record | 0.9,0.8,1,0.9,0.9 → record | 0.8,0.9,0.9,0.9,0.8 → record | 0.8,0.8,0.7,0.9,0.9 → record | 0.9,0.7,0.7,0.8,0.9 → record |
| E_agent_cost | lower | 0.379889,0.533056,0.560255,0.404304,0.558194 | 0.525114,0.476231,0.480911,0.393744,0.522393 → indistinguishable | 0.513502,0.548815,0.530001,0.463461,0.556847 → indistinguishable | 0.356306,0.443821,0.407502,0.396688,0.513125 → indistinguishable | 0.37809,0.353663,0.373878,0.592172,0.3752 → indistinguishable | 0.232821,0.23049,0.249602,0.249254,0.251607 → better |
| E_owner_read_chars | lower | 7313,7319,6701,7304,6397 | 6488,7227,6841,6849,7882 → indistinguishable | 7993,8596,9383,8504,7355 → worse | 7008,7273,7181,7190,7482 → indistinguishable | 7109,7327,6132,7200,7358 → indistinguishable | 4117,3835,3859,4402,3843 → better |
| E_wall_s | lower | 210.7,252.3,249.5,229.2,265.9 | 242.9,238,239,226.5,261.4 → indistinguishable | 244.3,259.6,262.6,250.4,274.2 → indistinguishable | 196,223.7,236.2,230.5,261.5 → indistinguishable | 200.9,203.6,217.7,268.8,219.2 → indistinguishable | 126.9,126.1,127.3,138.6,131.6 → better |
