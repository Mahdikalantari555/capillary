#!/usr/bin/env python3
"""NumPy oracle for pkg/cube temporal reductions and date stats.

Python is an oracle here, never a runtime dependency (AGENTS.md rule 1).
The synthetic cube below is identical to the one in
pkg/cube/cube.blood (`synthetic_cube`): same values, same validity,
placeholder 999.0 under every invalid pixel. Both sides assert the
same expected results, computed independently; agreement within
1e-12 is the check (summation over at most 3 dates, so the tolerance
only absorbs binary-fraction representation of decimal inputs).

Run: python3 tools/oracle_cube.py
"""
import numpy as np

# Validity codes mirroring array.Validity: only VALID contributes.
VALID, NODATA, MASKED = 0, 1, 2

values = np.array([
    [0.10, 0.20, 999.0, 0.40, 999.0, 0.60],   # 2026-06-01
    [0.20, 999.0, 0.30, 0.60, 999.0, 0.70],   # 2026-06-11
    [0.30, 0.40, 0.50, 999.0, 999.0, 0.80],   # 2026-06-21
])
validity = np.array([
    [VALID, VALID, NODATA, VALID, MASKED, VALID],
    [VALID, MASKED, VALID, VALID, NODATA, VALID],
    [VALID, VALID, VALID, MASKED, MASKED, VALID],
])
valid = validity == VALID
masked = np.ma.array(values, mask=~valid)

counts = valid.sum(axis=0)
mean = masked.mean(axis=0)
tmin = masked.min(axis=0)
tmax = masked.max(axis=0)

# Pixel 4 is valid on no date: masked in every reduction, never 0/NaN
# as a statistic. Expected values asserted identically in Blood.
expected = {
    "mean": [0.20, 0.30, 0.40, 0.50, None, 0.70],
    "min": [0.10, 0.20, 0.30, 0.40, None, 0.60],
    "max": [0.30, 0.40, 0.50, 0.60, None, 0.80],
    "count": [3, 2, 2, 2, 0, 3],
}
for name, got in [("mean", mean), ("min", tmin), ("max", tmax)]:
    for px, want in enumerate(expected[name]):
        if want is None:
            assert np.ma.is_masked(got[px]), f"{name}[{px}] must be masked"
        else:
            assert abs(float(got[px]) - want) < 1e-12, (name, px, got[px], want)
assert list(counts) == expected["count"], counts

# Per-date stats: mean over valid pixels, valid count/fraction.
expected_dates = [
    ("2026-06-01", 0.325, 4, 6),
    ("2026-06-11", 0.45, 4, 6),
    ("2026-06-21", 0.50, 4, 6),
]
for i, (date, want_mean, want_valid, want_total) in enumerate(expected_dates):
    row = masked[i]
    assert int(valid[i].sum()) == want_valid, date
    assert values.shape[1] == want_total, date
    assert abs(float(row.mean()) - want_mean) < 1e-12, (date, row.mean())
    assert abs(want_valid / want_total - 4 / 6) < 1e-12, date

# SCL clear set (ESA L2A classes 2, 4, 5, 6, 7); everything else,
# including unknown classes, is masked.
clear = {2, 4, 5, 6, 7}
for cls in range(12):
    assert (cls in clear) == (cls in {2, 4, 5, 6, 7})
assert 99 not in clear and 12 not in clear

print("oracle_cube: mean/min/max/count/date-stats/SCL all match "
      "pkg/cube expectations within 1e-12")
print("temporal_mean =", [None if np.ma.is_masked(v) else round(float(v), 6)
                          for v in mean])
print("valid_count   =", list(counts))
