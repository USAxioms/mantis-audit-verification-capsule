from fractions import Fraction as F
from math import isqrt
import data as D

IMG_TOK = 576
TOL = F(298, 10)  # axiom A6: 0.05 * 576 + 0.5 + 0.5
CTX = 8192


def half_up(x):
    return (2 * x.numerator + x.denominator) // (2 * x.denominator)


def mean(vals):
    return F(sum(vals), len(vals))


def wmean(rows, key):
    return F(sum(r["n"] * r[key] for r in rows), sum(r["n"] for r in rows))


def umean(rows, key):
    return mean([r[key] for r in rows])


def mean_gap(a_name, b_name, drop=()):
    a, b = D.T5[a_name], D.T5[b_name]
    idx = [i for i in range(len(a)) if a[i] is not None and b[i] is not None and i not in drop]
    return F(sum(a[i] - b[i] for i in idx), len(idx)), len(idx)


def best(names, col):
    return max((D.T5[k][col], k) for k in names if D.T5[k][col] is not None)


def groups():
    mantis = [k for k in D.T5 if k.startswith("Mantis-")]
    base = [k for k in D.T5 if k not in mantis and k not in ("GPT-4V/o", "Random")]
    return mantis, base


def delta_over_sota(col):
    mantis, base = groups()
    return best(mantis, col)[0] - best(base, col)[0]


def best_open_row(col):
    mantis, base = groups()
    return best(mantis + base, col)[1]


def beats(a_vals, b_vals):
    return [i for i, (x, y) in enumerate(zip(a_vals, b_vals)) if x > y]


def gpt_beats_best_mantis():
    mantis, _ = groups()
    return beats(D.T5["GPT-4V/o"], [best(mantis, c)[0] for c in range(8)])


def count_below(row, ref):
    cells = 0
    below = 0
    for i, v in enumerate(row):
        if v is not None:
            cells += 1
            if v < ref[i]:
                below += 1
    return below, cells


def below_random():
    parts = [count_below(row, D.T5["Random"]) for k, row in D.T5.items() if k not in ("GPT-4V/o", "Random")]
    return sum(p[0] for p in parts), sum(p[1] for p in parts)


def margin_over_random(name):
    row = D.T5[name]
    return [row[i] - D.T5["Random"][i] for i in range(8) if row[i] is not None]


def exceeds(d_units, n):
    # (d/1e4)^2 > (1.96)^2 * 1/(2n)  <=>  d^2 * 625 * 2n > 2401 * 1e8   (exact integers)
    return d_units * d_units * 625 * 2 * n > 2401 * 10 ** 8


def sig_flags(deltas, ns):
    return [exceeds(d, n) for d, n in zip(deltas, ns)]


def row_residual(r):
    return F(r["lenti"] - r["lent"]) - F(r["avgi"] * IMG_TOK, 10)


def inconsistent_rows(rows, tol):
    return [r["name"] for r in rows if abs(row_residual(r)) > tol]


def overflow_avg(rows, ctx):
    return [r["name"] for r in rows if r["lenti"] > ctx]


def overflow_max(rows, ctx):
    return [r["name"] for r in rows if r["maxi"] * IMG_TOK > ctx]


def total_means(rows, key):
    return umean(rows, key), wmean(rows, key)


def ratio(a, b):
    return F(a, b)


def avg_matches():
    return [k for k, (v, rep) in D.T6.items() if half_up(mean(v)) == rep]


def avg_excluding(name, idx):
    v = D.T6[name][0]
    return mean([x for i, x in enumerate(v) if i != idx])


def step_deltas(rows):
    ms = [mean(v) for _, v in rows]
    return [b - a for a, b in zip(ms, ms[1:])]


def neg_cells(rows):
    return sum(1 for a, b in zip(rows, rows[1:]) for x, y in zip(a, b) if y < x)


def diffs(a, b):
    return [y - x for x, y in zip(a, b)]


def otter_gap():
    return D.T5["Otter-Image"][2] - D.T13["Otter"][2]


def min_detectable(n):
    # smallest integer d (units 1e-4) with d^2 * 625 * 2n > 2401 * 1e8, i.e. exceeds(d, n) is True
    t = F(2401 * 10 ** 8, 1250 * n)
    return isqrt(t.numerator // t.denominator) + 1


def rows_within(rows, tol):
    return len(rows) - len(inconsistent_rows(rows, tol))


def five(name):
    return D.T5[name][:5]
