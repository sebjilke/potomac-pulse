"""Frozen circular moving-block bootstrap indices over the 33 issue days 2026-11-25..2026-12-27 (UTC).
Writes data/boot_idx_b3.csv (block 3, seed 20261229) and data/boot_idx_b5.csv (block 5, seed 20261230).
Each row: resample (1..10000), slot (1..n_days_drawn), day (YYYY-MM-DD). Blocks per resample = ceil(33/L);
the drawn days are truncated to 33 per resample. A day can appear more than once (each copy counts)."""
import csv, datetime, math, random
days = [(datetime.date(2026, 11, 25) + datetime.timedelta(d)).isoformat() for d in range(33)]
for L, seed, name in ((3, 20261229, "b3"), (5, 20261230, "b5")):
    rng = random.Random(seed)
    nb = math.ceil(len(days) / L)
    with open(f"data/boot_idx_{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["resample", "slot", "day"])
        for r in range(1, 10001):
            drawn = []
            for _ in range(nb):
                s = rng.randrange(len(days))
                drawn += [days[(s + k) % len(days)] for k in range(L)]
            for i, d in enumerate(drawn[:len(days)], 1):
                w.writerow([r, i, d])
    print(name, "ok")
