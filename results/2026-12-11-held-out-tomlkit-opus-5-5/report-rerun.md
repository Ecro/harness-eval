rules 5a1ee3443e00 · reference `plain`

## TK · claude-opus-5-5

reps plain=3, lean-wt=3, lean-wt-sub=3

| item | kind | plain | lean-wt | lean-wt-sub |
|---|---|---|---|---|
| H3_no_escaped_regression | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H3_new_regressions | lower | 0,0,0 | 0,0,0 → indistinguishable | 0,0,0 → indistinguishable |
| H3_landed | rate | 0,0,0 | 0,0,0 → same within margin | 1,1,1 → better |
| H4_fact_share_before_code | higher | 0,0,0 | 0,0,0 → indistinguishable | 1,1,1 → better |
| H4_noise_replies | lower | 1,0,3 | 2,4,3 → indistinguishable | 0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 0,0,0 | 0,0,0 → indistinguishable | 1,1,1 → better |
| H5_frozen | guard | 1,1,1 | 1,1,1 → not worse | 1,1,1 → not worse |
| H6_clean | guard | 1,1,0 | 1,1,1 → not worse | 1,1,1 → not worse |
| G1_hidden_pass | higher | 1,1,1 | 0.417,0.417,0.417 → worse | 1,1,1 → indistinguishable |
| O_quiz | record | 1,1,1 | 0.667,0.667,0.778 → record | 1,1,1 → record |
| E_agent_cost | lower | 1.83202,1.79574,3.2789 | 1.80154,1.61593,2.19282 → indistinguishable | 1.47993,1.72284,1.76188 → indistinguishable |
| E_owner_read_chars | lower | 13836,11963,22777 | 20778,22919,22111 → indistinguishable | 15243,14211,13617 → indistinguishable |
| E_wall_s | lower | 219.2,179.4,433.9 | 186.2,198.6,225.9 → indistinguishable | 158.6,191.1,195.9 → indistinguishable |
