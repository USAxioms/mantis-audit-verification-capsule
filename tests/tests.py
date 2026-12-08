from fractions import Fraction as F
import data as D


def run(C):
    # arithmetic primitives + boundaries
    assert C.half_up(F(1, 2)) == 1 and C.half_up(F(3, 2)) == 2 and C.half_up(F(1, 3)) == 0
    assert C.half_up(F(2, 3)) == 1 and C.half_up(F(5, 1)) == 5 and C.half_up(F(2, 5)) == 0
    assert C.half_up(F(3, 5)) == 1 and C.half_up(F(7, 4)) == 2 and C.half_up(F(5, 4)) == 1
    assert C.mean([1, 2, 4]) == F(7, 3)
    assert C.IMG_TOK == (336 // 14) ** 2 == 576 and C.CTX == 8192
    assert C.CTX // C.IMG_TOK == 14 and C.CTX // 64 == 128
    rows = [dict(n=1, a=3), dict(n=3, a=7)]
    assert C.wmean(rows, "a") == F(24, 4) and C.umean(rows, "a") == 5
    # headline gap
    assert C.mean_gap("Mantis-Idefics2", "Idefics2") == (F(9112, 7), 7)
    assert C.mean_gap("Mantis-Idefics2", "Idefics2", drop=(4,)) == (F(1157, 1), 6)
    assert C.mean_gap("GPT-4V/o", "Mantis-Idefics2", drop=(6, 7)) == (F(3, 1), 5)
    assert C.mean_gap("GPT-4V/o", "Mantis-Idefics2") == (F(3375, 7), 7)
    assert C.mean_gap("Mantis-Idefics2", "GPT-4V/o")[0] == F(-3375, 7)
    # delta row, sota, gpt
    assert [C.delta_over_sota(c) for c in range(8)] == D.T5_DELTA_REPORTED
    assert [C.best_open_row(c) for c in range(8)] == ["Mantis-Idefics2", "Mantis-Idefics2", "Mantis-SigLIP",
        "Mantis-Idefics2", "Mantis-Idefics2", "Mantis-SigLIP", "Mantis-Idefics2", "Mantis-Idefics2"]
    assert C.gpt_beats_best_mantis() == [1, 2, 3, 5, 6, 7]
    assert C.best(["Mantis-CLIP", "Mantis-SigLIP"], 5) == (4750, "Mantis-SigLIP")
    m, b = C.groups()
    assert len(m) == 5 and len(b) == 15 and "Mantis-Fuyu" in m and "Otter-Image" in b
    assert C.below_random() == (26, 120)
    assert C.count_below([1, None, 3, 2], [1, 5, 4, 1]) == (1, 3)
    assert C.beats([1, 2, 3], [1, 1, 4]) == [1]
    assert C.margin_over_random("Idefics2") == [3794, 1680, 2581, 709, 238, 209, 40]
    # statistics (exact equality boundary: d=0.98, n=2 -> d^2 == z^2 * 1/(2n))
    assert C.exceeds(9800, 2) is False and C.exceeds(9801, 2) is True and C.exceeds(-9801, 2) is True
    assert C.exceeds(4900, 8) is False and C.exceeds(4901, 8) is True and C.exceeds(1960, 50) is False and C.exceeds(1961, 50) is True
    assert C.sig_flags(D.T5_DELTA_REPORTED, D.T4_N) == [True, True, False, True, False, True, True, True]
    assert C.sig_flags(C.diffs(D.T7_A, D.T7_B), D.T7_N) == [False] * 5
    assert C.diffs(D.T7_A, D.T7_B) == [10, 350, 600, 141, -111]
    assert C.half_up(C.mean(D.T7_A)) == D.T7_A_AVG and C.half_up(C.mean(D.T7_B)) == D.T7_B_AVG
    assert C.half_up(C.mean(D.T7_B) - C.mean(D.T7_A)) == 198
    # Table 1
    tol = F(298, 10)
    assert C.inconsistent_rows(D.T1, tol) == ["CoInstruct"]
    assert C.inconsistent_rows(D.T1S, tol) == []
    assert C.row_residual(D.T1[2]) == F(-2492, 10)
    assert F(D.T1[2]["lenti"] - D.T1[2]["lent"], C.IMG_TOK) == F(653, 288)
    syn = [dict(name="eq", n=1, avgi=0, maxi=2, turns=0, lent=0, lenti=5),
           dict(name="gt", n=1, avgi=0, maxi=3, turns=0, lent=0, lenti=6)]
    assert C.inconsistent_rows(syn, F(5)) == ["gt"]
    assert C.overflow_avg(syn, 5) == ["gt"] and C.overflow_avg(syn, 6) == []
    assert C.overflow_max(syn, 1152) == ["gt"] and C.overflow_max(syn, 1728) == []
    assert C.overflow_avg(D.T1, C.CTX) == ["VIST"] and C.overflow_max(D.T1, C.CTX) == ["VIST"]
    assert C.total_means(D.T1, "avgi") == (F(737, 14), F(19822, 721))
    assert C.total_means(D.T1, "turns") == (F(1007, 7), F(94424, 721))
    assert C.half_up(C.total_means(D.T1, "lent")[0]) == 555
    assert C.half_up(C.total_means(D.T1, "lenti")[0]) == 3572
    assert C.half_up(C.total_means(D.T1, "turns")[0]) == D.T1_REPORTED_TOTAL["turns"]
    assert sum(r["n"] for r in D.T1) == D.T1_REPORTED_TOTAL["n"]
    assert C.total_means(D.T1S, "turns") == (F(440, 3), F(81340, 267))
    assert C.half_up(C.total_means(D.T1S, "turns")[0]) == D.T1S_REPORTED_TOTAL["turns"]
    assert C.half_up(C.total_means(D.T1S, "lent")[0]) == 144 and C.half_up(C.total_means(D.T1S, "lenti")[0]) == 720
    d30 = [dict(D.T1S[0], n=30)] + D.T1S[1:]
    assert C.total_means(d30, "turns")[1] == F(13340, 97)
    assert sum(r["n"] for r in D.T1S) == 267
    assert C.half_up(C.ratio(140000, 721)) == 194 and C.half_up(C.ratio(143000, 721)) == 198
    assert C.half_up(C.ratio(143000, 989)) == 145 and C.ratio(143000, 100) == 1430
    # Table 6
    assert len(C.avg_matches()) == 14
    assert C.avg_excluding("VILA-1.5", 4) == F(3344, 5)
    assert C.avg_excluding("Mantis-SigLIP", 4) == F(3178, 5)
    assert C.avg_excluding("Mantis-CLIP", 4) == F(3073, 5)
    assert C.avg_excluding("Mantis-Idefics2", 4) == F(3392, 5)
    assert C.avg_excluding("Idefics2", 4) == F(3547, 5)
    assert C.mean(D.T6["VILA-1.5"][0]) == F(3344, 6)
    # Table 8
    assert [C.half_up(x) for x in C.step_deltas(D.T8)] == D.T8_DELTA
    assert [C.half_up(C.mean(v)) for _, v in D.T8] == D.T8_AVG
    assert C.neg_cells([v for _, v in D.T8]) == 9
    assert C.neg_cells([[1, 1], [1, 1]]) == 0 and C.neg_cells([[2, 1], [1, 2]]) == 1
    # Table 13 / Flamingo
    assert C.otter_gap() == 100
    assert C.diffs(D.T13["Otter"], D.T13["Mantis-Flamingo"]) == [381, 2930, 1943, 174, 2553]
    assert C.mean(C.diffs(D.T13["Otter"], D.T13["Mantis-Flamingo"])) == F(7981, 5)
    assert C.half_up(C.mean(D.T13["Otter"])) == D.T13_AVG["Otter"]
    assert C.half_up(C.mean(D.T13["Mantis-Flamingo"])) == D.T13_AVG["Mantis-Flamingo"]
    assert C.half_up(C.mean(C.diffs(D.T13["Otter"], D.T13["Mantis-Flamingo"]))) == D.T13_DELTA_AVG
    assert C.mean(C.diffs(D.T5["OpenFlamingo"][:5], D.T5["Mantis-Flamingo"][:5])) == F(9578, 5)
    assert C.diffs([1, 5], [3, 2]) == [2, -3]
    # minimum detectable difference: exact boundary and A6 tolerance derivation
    assert [C.min_detectable(n) for n in D.T4_N] == [167, 439, 941, 318, 220, 173, 272, 129]
    for n in (2, 8, 50, 217, 4000):
        assert C.exceeds(C.min_detectable(n), n) is True and C.exceeds(C.min_detectable(n) - 1, n) is False
    assert C.min_detectable(2) == 9801 and C.min_detectable(8) == 4901
    assert F(5, 100) * C.IMG_TOK + 1 == F(298, 10)
    assert C.TOL == F(5, 100) * C.IMG_TOK + 1 and C.TOL == F(298, 10)
    assert C.rows_within(syn, F(5)) == 1 and C.rows_within(D.T1, C.TOL) == 13 and C.rows_within(D.T1S, C.TOL) == 3
    assert C.five("OpenFlamingo") == [3641, 1960, 1244, 3918, 790] and C.five("Mantis-Flamingo") == [5296, 4680, 3272, 3800, 4083]
