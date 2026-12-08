# Transcription of Mantis (TMLR 11/2024) tables. [text-layer] source: pdf SHA-256 70b99c4d...ff47
# Table 5/6/7/8/13 values are integers in hundredths (T6: tenths). None = "-" in the paper.
T5_COLS = ["NLVR2", "Q-Bench", "Mantis-Eval", "BLINK", "MVBench", "MileBench", "MuirBench", "MMIU"]
T4_N = [6967, 1000, 217, 1901, 4000, 6440, 2600, 11600]
T5 = {
 "GPT-4V/o":        [8880, 7652, 6267, 5114, 4350, 5300, 6800, 5570],
 "Random":          [4893, 4020, 2304, 3809, 2730, 2230, 2399, 2740],
 "Kosmos2":         [4900, 3510, 3041, 3750, 2162, None, None, None],
 "LLaVA-v1.5":      [5388, 4932, 3134, 3713, 3600, 3800, 2346, 1920],
 "LLaVA-V1.6":      [5888, 5480, 4562, 3955, 4090, 3810, None, 2220],
 "Qwen-VL-Chat":    [5872, 4590, 3917, 3117, 4215, 3910, None, 1590],
 "Fuyu":            [5110, 4915, 2719, 3659, 3020, None, None, None],
 "BLIP-2":          [5942, 5120, 4977, 3945, 3140, None, None, None],
 "InstructBLIP":    [6026, 4430, 4562, 4224, 3250, None, None, None],
 "CogVLM":          [5858, 5320, 4516, 4154, 3730, None, 2085, None],
 "OpenFlamingo":    [3641, 1960, 1244, 3918, 790, 2740, 2373, None],
 "Otter-Image":     [4915, 1750, 1429, 3626, 1530, None, None, None],
 "Idefics1":        [5463, 3060, 2811, 2469, 2642, None, 3543, 1280],
 "VideoLLaVA":      [5648, 4570, 3594, 3892, 4430, None, None, None],
 "Emu2-Chat":       [5816, 5005, 3779, 3620, 3972, None, None, None],
 "VILA-1.5":        [7645, 4570, 5115, 3930, 4940, 4440, None, None],
 "Idefics2":        [8687, 5700, 4885, 4518, 2968, None, 2608, 2780],
 "Mantis-Fuyu":     [7241, 5410, 3779, 3987, 3912, None, None, None],
 "Mantis-Flamingo": [5296, 4680, 3272, 3800, 4083, None, None, None],
 "Mantis-CLIP":     [8466, 6600, 5576, 4706, 4830, None, 3738, None],
 "Mantis-SigLIP":   [8743, 6990, 5945, 4635, 5015, 4750, 3612, None],
 "Mantis-Idefics2": [8971, 7520, 5714, 4905, 5138, None, 4450, 4560],
}
T5_DELTA_REPORTED = [284, 1820, 830, 387, 198, 310, 907, 1780]
# Table 6 (tenths): TextVQA, VQA, MMB, MMMU, OKVQA, SQA ; reported Avg
T6 = {
 "OpenFlamingo":    ([463, 580, 324, 287, 514, 457], 438),
 "Idefics1":        ([393, 688, 453, 325, 504, 516], 480),
 "InstructBLIP":    ([336, 752, 383, 306, 452, 706], 489),
 "Yi-VL":           ([448, 725, 684, 391, 513, 717], 580),
 "Qwen-VL-Chat":    ([638, 782, 618, 359, 566, 682], 608),
 "LLaVA-1.5":       ([582, 766, 648, 353, 534, 704], 598),
 "LLaVA-1.6":       ([649, 818, 674, 358, 440, 685], 604),
 "Emu2-Chat":       ([666, 849, 636, 363, 648, 653], 636),
 "CogVLM":          ([704, 823, 658, 321, 648, 656], 635),
 "VILA-1.5":        ([644, 809, 723, 369, 0, 799], 557),
 "Idefics2":        ([704, 791, 757, 430, 535, 865], 680),
 "Mantis-CLIP":     ([564, 730, 660, 381, 530, 738], 601),
 "Mantis-SigLIP":   ([592, 749, 687, 401, 554, 749], 622),
 "Mantis-Idefics2": ([635, 776, 757, 411, 526, 813], 653),
}
# Table 7: NLVR2, Q-Bench, Mantis-Eval, BLINK, MVBench (hundredths)
T7_A = [7673, 5700, 4700, 4379, 4708]; T7_A_AVG = 5432
T7_B = [7683, 6050, 5300, 4520, 4597]; T7_B_AVG = 5630
T7_N = [6967, 1000, 217, 1901, 4000]
# Table 8 rows (hundredths) same 5 benchmarks; reported avg and delta
T8 = [
 ("Idefics2-8B", [8687, 5700, 4885, 4518, 2968]),
 ("+Coref",      [8448, 6320, 5714, 4858, 4940]),
 ("+Compare",    [8592, 6900, 5392, 4800, 4833]),
 ("+Reason",     [8962, 6850, 6221, 4831, 4793]),
 ("+Temporal",   [8954, 6700, 6129, 4934, 5002]),
]
T8_AVG = [5352, 6056, 6103, 6331, 6344]
T8_DELTA = [704, 47, 228, 12]
# Table 13
T13 = {"Otter": [4915, 1750, 1329, 3626, 1530], "Mantis-Flamingo": [5296, 4680, 3272, 3800, 4083]}
T13_AVG = {"Otter": 2630, "Mantis-Flamingo": 4226}
T13_DELTA_AVG = 1596
# Table 1: n in K; avgi/turns in tenths; lent/lenti tokens
def _r(name, n, avgi, maxi, turns, lent, lenti):
    return dict(name=name, n=n, avgi=avgi, maxi=maxi, turns=turns, lent=lent, lenti=lenti)
T1 = [
 _r("LLaVA-665k-multi", 313, 20, 4, 214, 558, 1710),
 _r("LRV-multi", 8, 35, 9, 834, 2234, 4251),
 _r("CoInstruct", 151, 27, 4, 75, 314, 1620),
 _r("Dreamsim", 16, 30, 3, 20, 103, 1831),
 _r("Spot-the-Diff", 8, 20, 2, 40, 121, 1273),
 _r("Birds-to-Words", 3, 20, 2, 20, 101, 1253),
 _r("NLVR2", 86, 20, 2, 20, 105, 1257),
 _r("IconQA", 64, 24, 6, 20, 71, 1454),
 _r("Contrast-Caption", 36, 38, 8, 76, 871, 3067),
 _r("ImageCoDe", 17, 100, 10, 10, 126, 5886),
 _r("Multi-VQA", 5, 40, 6, 110, 1102, 3417),
 _r("VIST", 7, 203, 50, 97, 530, 12238),
 _r("NExT-QA", 4, 80, 8, 176, 572, 5180),
 _r("STAR", 3, 80, 8, 302, 961, 5569),
]
T1_REPORTED_TOTAL = dict(n=721, avgi=47, maxi=50, turns=144, lent=555, lenti=3584)
T1S = [
 _r("DVQA", 200, 10, 1, 400, 304, 880),
 _r("DocVQA", 39, 10, 1, 20, 62, 638),
 _r("ChartQA", 28, 10, 1, 20, 66, 642),
]
T1S_REPORTED_TOTAL = dict(n=268, avgi=10, maxi=1, turns=147, lent=144, lenti=720)

# Source anchors: PDF page (1-based) and caption prefix of each transcribed table.
SOURCE_PAGES = {"T1": 4, "T4": 7, "T5": 8, "T6": 8, "T7": 10, "T8": 10, "T13": 22}
TABLE_CAPTIONS = {
 "T1": "Table 1: The statistics of Mantis-Instruct",
 "T4": "Table 4: Statistics of the evaluation dataset",
 "T5": "Table 5: Evaluation results on multi-image benchmarks",
 "T6": "Table 6: Evaluation results of Mantis on various single-image",
 "T7": "Table 7: Ablation on whether multi-image pre-training is necessary",
 "T8": "Table 8: Data ablation study results",
 "T13": "Table 13: Comparison of Mantis-Flamingo",
}
