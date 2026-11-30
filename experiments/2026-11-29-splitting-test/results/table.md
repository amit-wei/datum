# Splitting test: results

Written by check.py; do not edit by hand. Pair agreement: the share of function pairs on
which two runs' groupings agree (together in both, or apart in both). Failed runs are
listed and not measured. The judge's readings are in summaries/.

## Per sample (reproducibility)

| Sample | Runs | Outcomes | Same outcome | Pair agreement, mean | Pair agreement, lowest | Identical run pairs | Validator clean |
|---|---|---|---|---|---|---|---|
| bakery-orders | 3 | split, split, split | yes | 0.99 | 0.99 | 1/3 | 3/3 |
| community-clinic | 2 | split, split | yes | 0.97 | 0.97 | 0/1 | 2/2 |
| greenhouse | 2 | split, stop | no | 0.27 | 0.27 | 0/1 | 2/2 |

## Per run

| Run | Status | Replies | Cost $ | Outcome | Children | Decisions | Uncovered | Functions changed | Groups | Validator errors / warnings | Judged |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bakery-orders-r1-35215e | ended | 2 | 3.86 | split | 4 | 1 | - | FUN-0K98, FUN-JHPR, FUN-NK0B, FUN-TXKZ, FUN-WQZF | {FUN-0K98, FUN-WQZF}; {FUN-2XJK, FUN-B74H, FUN-JHPR, FUN-K0WA, FUN-NR3Q, FUN-PEWC, FUN-Q5GE}; {FUN-549N}; {FUN-BN3K, FUN-QXVN}; {FUN-NK0B, FUN-TXKZ} | 0 / 0 | yes |
| bakery-orders-r2-4cb473 | ended | 1 | 2.74 | split | 4 | 1 | - | FUN-0K98, FUN-JHPR, FUN-JR2A (added), FUN-NK0B, FUN-NR3Q, FUN-TXKZ | {FUN-0K98}; {FUN-2XJK, FUN-B74H, FUN-JHPR, FUN-K0WA, FUN-NR3Q, FUN-PEWC, FUN-Q5GE}; {FUN-549N}; {FUN-BN3K, FUN-QXVN}; {FUN-NK0B, FUN-TXKZ}; {FUN-WQZF} | 0 / 0 | yes |
| bakery-orders-r3-2b2fad | ended | 4 | 10.84 | split | 4 | 1 | - | FUN-0K98, FUN-549N, FUN-7876 (added), FUN-JHPR, FUN-M6B6 (added), FUN-NK0B, FUN-NR3Q, FUN-PEWC, FUN-Q5GE, FUN-TXKZ, FUN-WQZF | {FUN-0K98, FUN-WQZF}; {FUN-2XJK, FUN-B74H, FUN-JHPR, FUN-K0WA, FUN-NR3Q, FUN-PEWC, FUN-Q5GE}; {FUN-549N}; {FUN-BN3K, FUN-QXVN}; {FUN-NK0B, FUN-TXKZ} | 0 / 0 | yes |
| community-clinic-r1-58a3ed | ended | 2 | 3.86 | split | 5 | 1 | - | FUN-E77N | {FUN-010P, FUN-0WMH, FUN-GPQV, FUN-KD8M, FUN-MQME, FUN-SV7W, FUN-WP98, FUN-XGTJ, FUN-YFF3}; {FUN-1AFX, FUN-1G4R, FUN-3ZNZ, FUN-42SH, FUN-ADZQ, FUN-WYM3, FUN-Y9QC}; {FUN-1F2N, FUN-7KK1, FUN-AJJB, FUN-K055, FUN-N4JA, FUN-XF2P}; {FUN-5M04, FUN-C58C, FUN-E3GM, FUN-E77N, FUN-GH35}; {FUN-E7Z0, FUN-MCY3, FUN-ZP3P} | 0 / 0 | yes |
| community-clinic-r1-d7f4c6 | failed: You've hit your 5-hour limit · resets 11:20pm (Europe/Berlin) · out of usage credits | 0 | 0.00 | none | 0 | 0 | - | - | - | 0 / 0 | - |
| community-clinic-r2-7c1861 | ended | 3 | 6.52 | split | 5 | 1 | - | FUN-010P, FUN-1G4R, FUN-5M04, FUN-7KK1, FUN-ADZQ, FUN-AJJB, FUN-E77N, FUN-K055, FUN-WYM3, FUN-XF2P, FUN-XGTJ | {FUN-010P, FUN-0WMH, FUN-GPQV, FUN-KD8M, FUN-MQME, FUN-WP98, FUN-XGTJ, FUN-YFF3}; {FUN-1AFX, FUN-1G4R, FUN-3ZNZ, FUN-42SH, FUN-ADZQ, FUN-WYM3, FUN-Y9QC}; {FUN-1F2N, FUN-7KK1, FUN-AJJB, FUN-K055, FUN-N4JA, FUN-SV7W, FUN-XF2P}; {FUN-5M04, FUN-C58C, FUN-E3GM, FUN-E77N, FUN-GH35}; {FUN-E7Z0, FUN-MCY3, FUN-ZP3P} | 0 / 0 | yes |
| community-clinic-r3-3b7c38 | failed: You've hit your 5-hour limit · resets 11:20pm (Europe/Berlin) · out of usage credits | 0 | 0.00 | none | 0 | 0 | - | - | - | 0 / 0 | - |
| contest-logger-r1-6e7017 | failed: You've hit your 5-hour limit · resets 11:20pm (Europe/Berlin) · out of usage credits | 0 | 0.00 | none | 0 | 0 | - | - | - | 0 / 0 | - |
| contest-logger-r2-2cb49a | failed: You've hit your 5-hour limit · resets 11:20pm (Europe/Berlin) · out of usage credits | 0 | 0.00 | none | 0 | 0 | - | - | - | 0 / 0 | - |
| contest-logger-r3-c06e32 | failed: You've hit your 5-hour limit · resets 11:20pm (Europe/Berlin) · out of usage credits | 0 | 0.00 | none | 0 | 0 | - | - | - | 0 / 0 | - |
| freelancer-invoicing-r1-cb11b3 | failed: You've hit your 5-hour limit · resets 11:20pm (Europe/Berlin) · out of usage credits | 0 | 0.00 | none | 0 | 0 | - | - | - | 0 / 0 | - |
| greenhouse-r1-6ec470 | ended | 3 | 5.38 | split | 4 | 1 | - | FUN-05B8, FUN-3K2D, FUN-744S, FUN-A2FC | {FUN-05B8, FUN-3K2D, FUN-A2FC}; {FUN-0T69, FUN-24PJ, FUN-563X, FUN-744S, FUN-MYGC, FUN-PCYS, FUN-X02B}; {FUN-68TR, FUN-B59M, FUN-F1TK}; {FUN-6K9W, FUN-F3XK} | 0 / 0 | yes |
| greenhouse-r1-7ea7e4 | ended | 1 | 1.80 | stop | 0 | 1 | - | - | {FUN-05B8, FUN-0T69, FUN-24PJ, FUN-3K2D, FUN-563X, FUN-68TR, FUN-6K9W, FUN-744S, FUN-A2FC, FUN-B59M, FUN-F1TK, FUN-F3XK, FUN-MYGC, FUN-PCYS, FUN-X02B} | 0 / 0 | yes |
