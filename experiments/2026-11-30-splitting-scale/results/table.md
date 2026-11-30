# Splitting scale: results

Written by check.py; do not edit by hand. Pair agreement: the share of function pairs on
which two runs' groupings agree (together in both, or apart in both). Failed runs are
listed and not measured. The judge's readings are in summaries/.

## Per sample (reproducibility)

| Sample | Runs | Outcomes | Same outcome | Pair agreement, mean | Pair agreement, lowest | Identical run pairs | Validator clean |
|---|---|---|---|---|---|---|---|
| pendentive | 1 | split | yes | - | - | 0/0 | 1/1 |
| regional-transit | 1 | split | yes | - | - | 0/0 | 1/1 |

## Per run

| Run | Status | Replies | Cost $ | Outcome | Children | Decisions | Uncovered | Functions changed | Groups | Validator errors / warnings | Judged |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pendentive-r1-eb4d1f | ended | 4 | 8.48 | split | 8 | 1 | - | FUN-0JGX, FUN-2E81 (added), FUN-2HR5, FUN-36Q7, FUN-8R55 (added), FUN-AYTA, FUN-EC7M, FUN-ES8B, FUN-F5JY, FUN-GNEK, FUN-HRJ4, FUN-KDVF, FUN-PW8K (added), FUN-R584 (added), FUN-W1AF | {FUN-09GB}; {FUN-0JGX}; {FUN-2HR5, FUN-MZS1}; {FUN-36Q7, FUN-3YQT, FUN-5SEF}; {FUN-AYTA, FUN-KDVF}; {FUN-EC7M, FUN-GTTY, FUN-W1AF}; {FUN-ES8B}; {FUN-F5JY}; {FUN-GNEK, FUN-HRJ4}; {FUN-RJSH} | 0 / 0 | yes |
| regional-transit-r1-daba3d | ended | 2 | 6.20 | split | 5 | 1 | - | FUN-2Y0T (added), FUN-3EEE, FUN-4TDJ (added), FUN-4Y4M, FUN-5ZYB, FUN-62NM (added), FUN-6BDW, FUN-CG01, FUN-GJE5, FUN-H6TB, FUN-NZDX (added), FUN-VV60, FUN-Y0BP | {FUN-2A0A, FUN-9FJ1, FUN-BDAP, FUN-K88G, FUN-X2E8}; {FUN-35K3, FUN-56JD, FUN-597C, FUN-59TR, FUN-6XE4, FUN-DYWY, FUN-F49T, FUN-GZGG, FUN-HPV5, FUN-JZ5J, FUN-TFD1, FUN-TFVM, FUN-V257, FUN-WCV9, FUN-WR1D, FUN-X50F, FUN-XZMX, FUN-Y0BP, FUN-YFS3}; {FUN-3EEE, FUN-4Y4M, FUN-A9TR, FUN-EN2Y, FUN-GQK4, FUN-H6TB, FUN-QQ5R, FUN-VDTJ}; {FUN-5ZYB, FUN-CG01, FUN-GJE5, FUN-VV60}; {FUN-6BDW, FUN-VRDE} | 0 / 0 | yes |
