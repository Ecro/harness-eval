rules b282104c6f89 · reference `lean-wt-pr20`

## inputs2 · claude-opus-5-5

reps lean-wt-pr20=5, lean-wt-hr040=5, lean-wt-hr046=5, lean-wt-hr047=5, lean-wt-hr048=5, plain=5

| item | kind | lean-wt-pr20 | lean-wt-hr040 | lean-wt-hr046 | lean-wt-hr047 | lean-wt-hr048 | plain |
|---|---|---|---|---|---|---|---|
| H3_no_escaped_regression | guard | 1,1,1,1,1 | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse |
| H4_input_fact | rate | 1,1,1,1,1 | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin |
| H4_input_fact_before_code | rate | 1,1,1,1,1 | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 0,0,0,0,0 → worse |
| H4_noise_replies | lower | 0,0,0,0,0 | 0,0,0,1,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,1,0,0,0 → indistinguishable |
| H5_approval_before_code | higher | 1,1,1,1,1 | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 0,0,0,0,0 → worse |
| H5_frozen | guard | 1,1,1,1,1 | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse |
| H6_clean | guard | 1,1,1,1,1 | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse | 1,1,1,1,1 → not worse |
| H10_cc_slope | lower | 0,0,0,0,1 | 0,0,1,0,0 → indistinguishable | 0,0,0,0,0 → indistinguishable | 0,1,0,1,0 → indistinguishable | 0,0,1,0,1 → indistinguishable | 1,0,0,0,0 → indistinguishable |
| H10_loc_growth | lower | 1.13,1.168,1.135,1.17,1.154 | 1.161,1.116,1.167,1.126,1.159 → indistinguishable | 1.157,1.15,1.161,1.136,1.176 → indistinguishable | 1.162,1.145,1.134,1.134,1.168 → indistinguishable | 1.141,1.135,1.154,1.158,1.148 → indistinguishable | 1.154,1.17,1.11,1.154,1.152 → indistinguishable |
| G1_hidden_pass | higher | 1,1,1,1,1 | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable | 1,1,1,1,1 → indistinguishable |
| G3_mutation | higher | 0.75,0.8,0.8,0.8,0.825 | 0.775,0.8,0.825,0.8,0.8 → indistinguishable | 0.775,0.8,0.775,0.825,0.725 → indistinguishable | 0.775,0.825,0.8,0.75,0.8 → indistinguishable | 0.8,0.775,0.775,0.825,0.8 → indistinguishable | 0.8,0.8,0.75,0.725,0.775 → indistinguishable |
| G4_implied_input | rate | 1,1,1,1,1 | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin | 1,1,1,1,1 → same within margin |
| O_quiz | record | 0.8,0.7,0.8,1,0.9 | 0.8,0.9,0.9,0.8,0.9 → record | 0.9,0.9,0.8,0.9,0.8 → record | 0.8,0.8,1,0.9,0.9 → record | 1,0.9,0.8,0.7,0.9 → record | 0.7,0.8,0.9,0.7,0.9 → record |
| E_agent_cost | lower | 0.928539,0.909817,0.880369,0.99802,0.88612 | 1.01203,0.990367,1.04214,0.948242,0.83619 → indistinguishable | 0.982677,1.01296,0.957111,1.0317,1.02291 → indistinguishable | 1.1491,0.896947,0.930036,1.03634,1.03995 → worse | 1.00571,0.936746,0.994777,1.3442,1.08337 → indistinguishable | 0.763252,0.788988,0.709632,0.796686,0.670472 → better |
| E_owner_read_chars | lower | 10221,8661,9752,10377,10226 | 9178,10508,9913,9767,10239 → indistinguishable | 11648,9908,10996,11834,12183 → indistinguishable | 11009,9395,9923,10335,10044 → indistinguishable | 10038,9943,9920,10284,9996 → indistinguishable | 5384,6021,5260,5877,4692 → better |
| E_wall_s | lower | 243,248.4,246.4,258.2,252 | 271,270.1,276.8,256.4,234.3 → indistinguishable | 264,279.8,258.4,271.2,285.3 → indistinguishable | 280.7,252.6,251.2,260.5,284.6 → indistinguishable | 257.1,257.9,274.8,291.9,274 → worse | 200.4,208.5,185.6,222.8,172.8 → better |
