# Replay of October and November, S and R (2026-11-28)

Builder's record. No analysis here. Node v24.12.0 (/usr/local/bin/node). Tool: `analysis/clock_build_2026-11-27/tools/replay_clock.mjs`, unchanged, today's code, `--clock=old` (the default, not written out). Runs made 2026-11-28.

## Commands
Paths are absolute. `<repo>` = /Users/sebjilke/Desktop/PotomacPulse, `<W>` = <repo>/analysis/version_review_2026-11-28. Run from `<repo>/analysis/clock_build_2026-11-27/tools`.
```
node replay_clock.mjs --in=<W>/data/hourly_S.csv --arm=L --gate=new --mode=hybrid --outdir=<W>/replay_S > <W>/replay_S/stdout.txt
node replay_clock.mjs --in=<W>/data/hourly_R.csv --arm=L --gate=new --mode=hybrid --outdir=<W>/replay_R > <W>/replay_R/stdout.txt
```
Regression (scratch folder, not kept in this folder: /private/tmp/claude-503/-Users-sebjilke/252f7c3c-5965-4854-a165-14468fc066da/scratchpad/version_inputs/regress_v39/):
```
node replay_clock.mjs --in=<repo>/analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv --arm=L --gate=new --mode=hybrid --outdir=<scratch>/regress_v39 > <scratch>/regress_v39/stdout.txt
```
Build and check scripts, in this order, each `python3 -I` from `tools/`: `02_pull_usgs.py`, `03_build_inputs.py`, `04_check_pull_vs_old.py`, `05_checks.py <scratch>/regress_v39`. The shadow files (about 110 MB each) are not for git (`.gitignore`: `replay_S/*.csv`, `replay_R/*.csv`); the hourly files S and R are kept.

## SHA-256 of inputs
| File | SHA-256 |
|---|---|
| analysis/rising-limb-travel-backtest/hourly_backtest_data_v39.csv | d1d3f6a515d0c90c1e0bc1b075c6b53977d34aa82e704e163b449785259c8c4f |
| analysis/clock_build_2026-11-27/tools/replay_clock.mjs | 65d012d3d4f6d202a4201d716be234115adfeb04c935dcc2f077dcdbe53a8e8c |
| analysis/version_review_2026-11-28/data/raw/supabase/tick_log.json | 931341e89c8603c94398896a0bb0bea38348a6ebf7c8eec3ecf310ed0955874b |
| analysis/version_review_2026-11-28/data/raw/usgs/PULL_MANIFEST.json | 1ed4ba80c3225e0053ea7cbb1c36ec657d612d29bdc54161acd3c1ebc0528b4f |
| analysis/version_review_2026-11-28/data/hourly_S.csv | 24a793c5676cfbb21467dcaf31762190ace079b7c389f16fc2406dc03b86d73f |
| analysis/version_review_2026-11-28/data/hourly_R.csv | ae1997951c031e34b22d9dc30a6957e599179d07fe18a3e2323fc4fdf2b91634 |
| analysis/version_review_2026-11-28/tools/02_pull_usgs.py | 865655168e9d5ecf0bce9bfbc63b2672f874e76e91a8539e738c3dab212e23e2 |
| analysis/version_review_2026-11-28/tools/03_build_inputs.py | 08c70c9ac91cbf4dabe8b8b9817f77554790f4de9b92627cd70291e9aa03eb70 |
| analysis/version_review_2026-11-28/tools/04_check_pull_vs_old.py | 85bb4434a71add4c7173f881b9e1bda3aa5720d28c4088e485028353ed5d89f1 |
| analysis/version_review_2026-11-28/tools/05_checks.py | 00361faa8e02ffc6a8ac83e4edad09e54e8ee960504f9387c174fd3f797e519d |

## SHA-256 of outputs
| File | SHA-256 | Bytes |
|---|---|---|
| replay_S/shadow_L.csv | 0e79470fdb8426d67654c7a2437ed90894042874eeab11f0f56ae38570347e21 | 110,337,085 |
| replay_S/learn_L.csv | 8ef347a1cb7de1e86716c5fa83f81d551feba09358c127974979b28a75680127 | 5,204,406 |
| replay_S/bins_L.csv | 2ba9a8027303e6977f7e025207b1ee85007cbd5421455b2884034855f0e08c6c | 1,660,895 |
| replay_S/counts_L.txt | b13f99a9b117476d33e271f27b5af09a362a0e8e5b5f8d8b5a367730a9d7db9a | 1,176 |
| replay_S/stdout.txt | 750df5237d36bf48b0ca3fee75b90de2d4555da4084f7c6998ecbca9d78d55a9 | 379 |
| replay_R/shadow_L.csv | d3489b7febf693152f155af08c5eeb66a08b0264c47bf97bb3757c3482796e72 | 110,336,805 |
| replay_R/learn_L.csv | 2940143e6e66948fabc2a1cfe470a37a802a82dea796095f1008dc5bb7b4bc57 | 5,205,782 |
| replay_R/bins_L.csv | ea1a3613808ca8f57189be7435f521289d471931eb9b406f2e0b0c2454881843 | 1,661,282 |
| replay_R/counts_L.txt | acdc1126bb0e3410d7c0978b13869a10e154cf9b80323dfb922189067f9eb145 | 1,176 |
| replay_R/stdout.txt | 15e361d268e0a120b5fc62d7905b337c22f9fefb52052f80793c4e1b7c0d418b | 379 |
| scratch_regress_v39/shadow_L.csv | dcc63931841b537a834962b9a7c60e6edfd3b72b8bd491b43af89bbba0ba5aba | 109,952,178 |
| scratch_regress_v39/learn_L.csv | be9c95c12ebb8dbf622f6ae1859830f63326bf026fdf31078e210e16c198b3e6 | 5,197,278 |
| scratch_regress_v39/bins_L.csv | ad2a48e19344468d5960492a3d95a5d936ead578789388b4b2fc30f331978eea | 1,658,625 |
| scratch_regress_v39/counts_L.txt | b02424e0a824f58e5a537b138ae1f75a63c505d05a23deb086932128b272b3a8 | 1,223 |
| scratch_regress_v39/stdout.txt | 21c38664d35aa50bb6b0dc0541dc1f8df8e9d6362a73cf84b341519f376608ce | 379 |
| data/fidelity_S_vs_log.csv | 6345c0262a365b872752d3059d5c80e6f8dda6995682e2d9b49370991362fbb1 | 126,077 |

The regression rows (shadow, learn, bins) equal the existing replay `analysis/onset_correction_2026-11-25/replay_L/` byte for byte (SHA-256 identical, listed in `data/checks_replay.json`). For the regression run, counts_L.txt differs from the existing one only in the command line (diff checked) and stdout.txt is byte-identical (SHA-256 21c38664...).

## Raw USGS answers
The 18 saved answers and their SHA-256 are in `data/raw/usgs/PULL_MANIFEST.json`.
