from fractions import Fraction as F
import checks as C
import data as D
import overlap as O


def canon(x):
    if isinstance(x, F):
        return f"{x.numerator}/{x.denominator}"
    if isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, (list, tuple)):
        return [canon(i) for i in x]
    if isinstance(x, dict):
        return {k: canon(x[k]) for k in sorted(x)}
    raise TypeError(type(x))


def _row(rows, name):
    return [r for r in rows if r["name"] == name][0]


def f01():
    return {"best_open": [C.best_open_row(c) for c in range(8)], "gpt_beats": C.gpt_beats_best_mantis()}


def f02():
    g7, n7 = C.mean_gap("Mantis-Idefics2", "Idefics2")
    g6, n6 = C.mean_gap("Mantis-Idefics2", "Idefics2", drop=(4,))
    return {"gap_hundredths_7": g7, "n7": n7, "gap_hundredths_excl_mvbench": g6, "n6": n6}


def f03():
    return {"margin_hundredths": C.margin_over_random("Idefics2")}


def f04():
    g5, n5 = C.mean_gap("GPT-4V/o", "Mantis-Idefics2", drop=(6, 7))
    g7, _ = C.mean_gap("GPT-4V/o", "Mantis-Idefics2")
    g, m = D.T5["GPT-4V/o"], D.T5["Mantis-Idefics2"]
    return {"five_gap_hundredths": g5, "n5": n5, "seven_gap_hundredths": g7,
            "muir_gap_hundredths": g[6] - m[6], "mmiu_gap_hundredths": g[7] - m[7]}


def f05():
    a = C.total_means(D.T1, "avgi")
    t = C.total_means(D.T1, "turns")
    li = C.total_means(D.T1, "lenti")
    return {"avgi_unweighted_tenths": a[0], "avgi_weighted_tenths": a[1], "avgi_reported_tenths": D.T1_REPORTED_TOTAL["avgi"],
            "turns_unweighted_tenths": t[0], "turns_weighted_tenths": t[1], "turns_reported_tenths": D.T1_REPORTED_TOTAL["turns"],
            "lenti_unweighted_rounded": C.half_up(li[0]), "lenti_reported": D.T1_REPORTED_TOTAL["lenti"]}


def f06():
    r = _row(D.T1, "CoInstruct")
    tol = C.TOL
    return {"flagged": C.inconsistent_rows(D.T1, tol), "tolerance": tol, "residual": C.row_residual(r),
            "expected_lenti": F(r["lent"]) + F(r["avgi"] * C.IMG_TOK, 10), "implied_images": F(r["lenti"] - r["lent"], C.IMG_TOK)}


def f07():
    d30 = [dict(D.T1S[0], n=30)] + D.T1S[1:]
    return {"turns_weighted_tenths_dvqa200": C.total_means(D.T1S, "turns")[1], "turns_weighted_tenths_dvqa30": C.total_means(d30, "turns")[1],
            "turns_reported_tenths": D.T1S_REPORTED_TOTAL["turns"], "listed_sum_k": sum(r["n"] for r in D.T1S),
            "reported_total_k": D.T1S_REPORTED_TOTAL["n"]}


def f08():
    v = _row(D.T1, "VIST")
    return {"avg_overflow": C.overflow_avg(D.T1, C.CTX), "max_overflow": C.overflow_max(D.T1, C.CTX), "ctx": C.CTX,
            "vist_avg_tokens": v["lenti"], "vist_max_image_tokens": v["maxi"] * C.IMG_TOK}


def f09():
    vila, sig, clip, ide = (C.avg_excluding(n, 4) for n in ("VILA-1.5", "Mantis-SigLIP", "Mantis-CLIP", "Mantis-Idefics2"))
    return {"okvqa_value_tenths": D.T6["VILA-1.5"][0][4], "reported_avg_tenths": D.T6["VILA-1.5"][1],
            "vila_avg5_tenths": vila, "siglip_avg5_tenths": sig, "clip_avg5_tenths": clip, "idefics2_avg5_tenths": ide,
            "vila_gt_siglip": C.beats([vila], [sig]) == [0], "vila_gt_clip": C.beats([vila], [clip]) == [0],
            "vila_lt_idefics2": C.beats([ide], [vila]) == [0]}


def f10():
    alt = list(D.T13["Otter"])
    alt[2] = D.T5["Otter-Image"][2]
    flam = D.T13["Mantis-Flamingo"]
    return {"table5_hundredths": D.T5["Otter-Image"][2], "table13_hundredths": D.T13["Otter"][2], "gap_hundredths": C.otter_gap(),
            "mean_gain_hundredths_t13": C.mean(C.diffs(D.T13["Otter"], flam)), "mean_gain_hundredths_if_t5": C.mean(C.diffs(alt, flam))}


def f11():
    d = C.diffs(D.T7_A, D.T7_B)
    return {"diffs": d, "sig": C.sig_flags(d, D.T7_N), "avg_gain_hundredths": C.half_up(C.mean(D.T7_B) - C.mean(D.T7_A)),
            "pretrain_ratio": C.ratio(143000, 100),
            "idefics2_minus_siglip_5bench_hundredths": C.mean(D.T5["Mantis-Idefics2"][:5]) - C.mean(D.T5["Mantis-SigLIP"][:5])}


def f12():
    return {"delta_hundredths": D.T5_DELTA_REPORTED, "n": D.T4_N, "sig": C.sig_flags(D.T5_DELTA_REPORTED, D.T4_N),
            "min_detectable_hundredths": [C.min_detectable(n) for n in D.T4_N]}


def f13():
    rows = [v for _, v in D.T8]
    return {"neg_cells": C.neg_cells(rows), "cells": (len(rows) - 1) * len(D.T8_AVG),
            "step_deltas_hundredths": [C.half_up(x) for x in C.step_deltas(D.T8)]}


def f14():
    parts = [C.count_below(D.T5[k], D.T5["Random"]) for k in C.groups()[1]]
    allb = C.below_random()
    return {"all_below_cells": list(allb), "baseline_below_cells": [sum(p[0] for p in parts), sum(p[1] for p in parts)],
            "openflamingo_below_cells": list(C.count_below(D.T5["OpenFlamingo"], D.T5["Random"])),
            "otter_below_cells": list(C.count_below(D.T5["Otter-Image"], D.T5["Random"]))}


def f15():
    r = O.compare({"a", "b", "c"}, {"b", "c", "d", "e"})
    return {"fixture_n_overlap": r["n_overlap"], "fixture_n_test": r["n_test"],
            "fixture_overlap_over_test": r["overlap_over_test"], "fixture_verdict": r["verdict"]}


def f16():
    return {"ratio_140M_over_721K": C.ratio(140000, 721), "ratio_143M_over_721K": C.ratio(143000, 721)}


def c01():
    computed = [C.delta_over_sota(c) for c in range(8)]
    return {"computed": computed, "all_match": computed == D.T5_DELTA_REPORTED}


def c02():
    return {"matching_rows": len(C.avg_matches()), "rows": len(D.T6)}


def c03():
    return {"avg_a_matches": C.half_up(C.mean(D.T7_A)) == D.T7_A_AVG, "avg_b_matches": C.half_up(C.mean(D.T7_B)) == D.T7_B_AVG,
            "delta_hundredths": C.half_up(C.mean(D.T7_B) - C.mean(D.T7_A))}


def c04():
    step = [C.half_up(x) for x in C.step_deltas(D.T8)]
    return {"averages_match": [C.half_up(C.mean(v)) for _, v in D.T8] == D.T8_AVG, "step_deltas_match": step == D.T8_DELTA,
            "step_deltas_hundredths": step}


def c05():
    return {"rows": len(D.T1), "rows_within_tolerance": C.rows_within(D.T1, C.TOL),
            "single_rows_within_tolerance": C.rows_within(D.T1S, C.TOL),
            "listed_instances_k": sum(r["n"] for r in D.T1), "reported_instances_k": D.T1_REPORTED_TOTAL["n"]}


def c06():
    return {"gain_hundredths": C.mean(C.diffs(C.five("OpenFlamingo"), C.five("Mantis-Flamingo")))}


def c07():
    a, b = D.T6["Idefics2"][1], D.T6["Mantis-Idefics2"][1]
    return {"idefics2_avg_tenths": a, "mantis_idefics2_avg_tenths": b, "relative_drop_percent": F(100 * (a - b), a)}
