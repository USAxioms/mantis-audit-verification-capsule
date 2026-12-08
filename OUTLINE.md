# Manuscript outline: audit of "Mantis: Interleaved Multi-Image Instruction Tuning" (TMLR 11/2024)

## 1. Scope, provenance, quarantine
- Target: 22-page PDF, sha256 recorded in MANIFEST.json; the PDF is not redistributed.
- Inspected: text layer, Tables 1 and 4-8 and 13. Not inspected: Figures 1-3 (page images).
- Quarantined (open or external): F03, F08, F15 (Section 5).

## 2. Root axioms
- A1 (definition): Exact arithmetic. Every quantity is an integer in a stated fixed-point unit or a rational number; means are quotients of integers and rounding is to nearest with ties upward.
- A2 (premise): Source values. The values printed in the audited paper (Tables 1, 4-8, 13 and the running text) are the data under audit; no model is retrained or re-evaluated.
- A3 (checked premise): Transcription fidelity. Transcribed values equal those in the paper's text layer, verified by row-level pattern matching and by page-anchored table captions.
- A4 (definition): Aggregation. An unweighted mean is the sum of subset values divided by their count; an instance-weighted mean weights each subset by its instance count.
- A5 (premise): Token model. In the 576-token variants one image occupies 576 tokens, equal to (336/14)^2, and the training context is 8,192 tokens, as stated in the paper.
- A6 (definition): Reporting tolerance. A value printed to one decimal carries rounding error of at most 0.05 and an integer count at most 0.5; the Table 1 row tolerance is 0.05 x 576 + 0.5 + 0.5 = 29.8 tokens.
- A7 (assumption): Sampling model. Benchmark accuracies are proportions over n items; per-item correctness of two systems is independent or non-negatively correlated; a proportion has variance at most 1/(4n); two-sided 95% confidence corresponds to z = 1.96, z^2 = 2401/625.
- A8 (definition, global): Evidence labels. VERIFIED-CODE: an executed check reproduces the value; DERIVED-ALGEBRA: follows from stated definitions; CONFIRMED-ERROR: internal contradiction; CONFIRMED-SCOPE-LIMIT: holds only in a narrower scope than stated; INFERENCE-ONLY: plausible but not shown; OPEN-CHECK: needs an artifact not available; UNVERIFIED-EXTERNAL: depends on an external fact not verified here.
- A9 (method, global): Acceptance rule. A statement is labeled VERIFIED-CODE only if its check output equals the stored expected value exactly and the check function passes the mutation gate.

## 3. Method
- Exact integers and Fractions only; no floating-point literals, true division or float() (lint stage).
- Layers L0-L5 (axioms, data, primitives, claim bindings, findings text, manuscript) are linked by a hash chain in which each layer's hash includes the hash of the layer beneath it.
- Each statement names one check function, one expected value, the axioms it relies on and the data tables it reads; the verifier recomputes the table list from the call graph and compares it with the declared list.
- Figures quoted in the tightened wording are re-rendered from the check output and must appear verbatim.
- Gates: golden assertions, three AST mutation gates (checks.py, claim_checks.py, overlap.py), ten negative controls, audit-log replay with hash anchors.

## 4. Statements bound to checks

### 4.1 Findings

| ID | Location | Labels | Check | Axioms | Tables | Falsification criterion |
|---|---|---|---|---|---|---|
| F01 | Abstract; Sec 3.4; Table 5 | VERIFIED-CODE, CONFIRMED-SCOPE-LIMIT | claim_checks.f01 | A1, A2 | T5 | GPT-4V/o row not above the best Mantis row in some listed column, or a non-Mantis open row is best in a column. |
| F02 | Abstract; Sec 1; Table 5 | VERIFIED-CODE | claim_checks.f02 | A1, A2, A4 | T5 | Recomputing the shared-benchmark mean from Table 5 gives a value other than 9112/7 hundredths. |
| F03 | Table 5 (Idefics2 row) | OPEN-CHECK | claim_checks.f03 | A1, A2 | T5 | Official Idefics2 scores on MMIU, MuirBench and MVBench under the same prompts exceed the Table 5 values by margins comparable to other baselines. |
| F04 | Sec 3.4; Table 5 | VERIFIED-CODE, CONFIRMED-SCOPE-LIMIT | claim_checks.f04 | A1, A2, A4 | T5 | Mean over the listed benchmark sets differs from 3/1 (five) or 3375/7 (seven) hundredths. |
| F05 | Table 1 (Total row) | CONFIRMED-ERROR, VERIFIED-CODE | claim_checks.f05 | A1, A2, A4, A6 | T1 | Weighted or unweighted recomputation from the Table 1 rows reproduces 4.7 images or 3584 T+I. |
| F06 | Table 1 (CoInstruct row) | CONFIRMED-ERROR, VERIFIED-CODE | claim_checks.f06 | A1, A2, A5, A6 | T1 | Another Table 1 row exceeds tolerance, or CoInstruct residual lies within it. |
| F07 | Table 1 (DVQA, single-image total) vs Appendix A.1 | CONFIRMED-ERROR | claim_checks.f07 | A1, A2, A3, A4 | T1 | Released single-image training counts show DVQA at 200K, or Appendix A.1 wording is absent from the text layer. |
| F08 | Sec 2.1; Sec 3.1; Table 1 (VIST) | DERIVED-ALGEBRA, OPEN-CHECK | claim_checks.f08 | A1, A2, A5 | T1 | Released training config shows VIST samples were filtered or truncated to fit, or the CLIP/SigLIP variants used 64-token images. |
| F09 | Table 6 (VILA-1.5 row) | CONFIRMED-ERROR, VERIFIED-CODE | claim_checks.f09 | A1, A2, A4 | T6 | VILA-1.5 has a valid OKVQA score in the source evaluation, or the five-task ordering differs. |
| F10 | Tables 5 and 13 | CONFIRMED-ERROR, VERIFIED-CODE | claim_checks.f10 | A1, A2 | T13, T5 | The two tables agree on Otter Mantis-Eval after correction of either transcription. |
| F11 | Abstract; Sec 3.4; Sec 3.6; Table 7 | CONFIRMED-SCOPE-LIMIT, VERIFIED-CODE | claim_checks.f11 | A1, A2, A7 | T5, T7 | A matched-backbone, multi-seed ablation at scale shows a significant gain or none. |
| F12 | Table 5 (Delta row); Table 4 | DERIVED-ALGEBRA | claim_checks.f12 | A1, A2, A7 | T4, T5 | A paired test on per-item outputs rejects the null for Mantis-Eval or MVBench. |
| F13 | Sec 3.6; Table 8 | VERIFIED-CODE, CONFIRMED-SCOPE-LIMIT | claim_checks.f13 | A1, A2 | T8 | Order-permuted ablations give consistent per-benchmark gains for every subset. |
| F14 | Table 5 (Random row vs model rows) | VERIFIED-CODE, INFERENCE-ONLY | claim_checks.f14 | A1, A2 | T5 | Re-scoring with lenient answer parsing leaves the below-Random counts unchanged (cause then not format). |
| F15 | Table 1 vs Table 4 (held-out labels) | UNVERIFIED-EXTERNAL, OPEN-CHECK | claim_checks.f15 | A2, A3 | - | src/overlap.py on real manifests reports ID_OVERLAP_FOUND (claim supported) or NO_ID_OVERLAP after normalisation (claim weakened; content overlap still untested). |
| F16 | Fig 2 caption; Sec 2.2; App A.1; Sec 2.1/4.1; Abstract; Sec 1 | CONFIRMED-ERROR | claim_checks.f16 | A1, A2, A3 | - | Any listed passage is absent from the text layer, or the rounded ratios differ. |

#### F01
- Original: Mantis-Idefics2 achieves SoTA on all the multi-image benchmarks.
- Tightened: Best open-source results on 8/8 benchmarks (Mantis-Idefics2 on 6/8; Mantis-SigLIP on Mantis-Eval and MileBench); GPT-4V/o is above the best Mantis on 6/8 (Q-Bench, Mantis-Eval, BLINK, MileBench, MuirBench, MMIU).

#### F02
- Original: Mantis-Idefics2 beats Idefics2-8B by an average of 13 absolute points.
- Tightened: Mantis-Idefics2 exceeds Idefics2 by 13.017 points averaged over the 7 shared benchmarks (11.570 excluding MVBench); the Idefics2 checkpoint and prompts are unspecified.

#### F03
- Original: Idefics2 is the strongest multi-image baseline; the 13-point gap measures the value of instruction tuning.
- Tightened: Idefics2 scores 0.40, 2.09 and 2.38 points above the Random row on MMIU, MuirBench and MVBench; the headline gap is protocol-sensitive until the checkpoint and prompts are fixed.

#### F04
- Original: Mantis-Idefics2 almost matches the overall performance of GPT-4V.
- Tightened: GPT-4V/o is ahead of Mantis-Idefics2 by 0.03 points on NLVR2, Q-Bench, Mantis-Eval, BLINK and MVBench; over the 7 benchmarks with both scores it is ahead by 4.82 (MuirBench 23.50, MMIU 10.10, both vs GPT-4o).

#### F05
- Original: Mantis-Instruct totals: 4.7 average images, 14.4 average turns, 555 text tokens, 3584 text+image tokens.
- Tightened: Table 1 'Total' rows are unweighted means over subsets (turns 14.4); instance-weighted values are 2.75 images and 13.10 turns; the reported 4.7 images matches neither the unweighted (5.26) nor the weighted value, and the reported 3584 T+I differs from the unweighted 3572.

#### F06
- Original: CoInstruct: 2.7 average images, 314 text tokens, 1620 text+image tokens.
- Tightened: CoInstruct: 314 text + 2.7x576 image tokens = 1869 is not the reported 1620 (residual -249.2 vs tolerance 29.8); 1620 implies 2.27 images per example.

#### F07
- Original: Single-image data total 268K with DVQA at 200K.
- Tightened: DVQA is listed at 200K (listed rows sum to 267K; reported total 268K) but Appendix A.1 states only 30K of 200K were used; the instance-weighted turn average is 13.75 with 30K and 30.46 with 200K, versus a reported 14.7 that equals the unweighted mean.

#### F08
- Original: Max context 8192 tokens; each image uses 576 tokens in LLaVA-architecture variants; VIST is a training subset.
- Tightened: VIST averages 12,238 tokens and its 50-image maximum is 28,800 image tokens, both above the 8,192-token context for 576-token variants; the truncation or filtering policy is unreported.

#### F09
- Original: VILA-1.5 single-image average is 55.7.
- Tightened: Table 6 averages VILA-1.5 with OKVQA = 0.0 (reported 55.7); over the other five tasks VILA-1.5 averages 66.88, above Mantis-SigLIP (63.56) and Mantis-CLIP (61.46) and below Mantis-Idefics2 (67.84).

#### F10
- Original: Table 13 results are sourced from Table 5.
- Tightened: Otter's Mantis-Eval score is 14.29 in Table 5 and 13.29 in Table 13; the reported mean gain of 15.96 uses 13.29 and becomes 15.76 with 14.29.

#### F11
- Original: Multi-image pre-training is not necessary; multi-image ability is not gained through massive pre-training.
- Tightened: A 100K interleaved subset (1/1430 of Idefics2's 143M) adds +1.98 on average in an ablation with no seeds reported; none of the five per-benchmark differences passes an unpaired worst-case 95% test; the Idefics2-SigLIP gap is 1.84 on five benchmarks and confounded by backbone.

#### F12
- Original: Mantis improves over the best baseline on every benchmark.
- Tightened: Under an unpaired worst-case 95% screen the Mantis-Eval (+8.30, n=217) and MVBench (+1.98, n=4000) improvements are not distinguishable from zero, since the smallest detectable differences at those sizes are 9.41 and 2.20 points; six of eight Delta entries pass; no seeds or confidence intervals are reported and each Delta is a best-of-five-variants maximum.

#### F13
- Original: As new subsets are added, performance continually improves, proving that every subset contributes positively.
- Tightened: 9 of 20 step-by-benchmark cells decline across the Table 8 additions; the five-benchmark mean rises at every step (+Temporal only 0.12), the first step compares against untuned Idefics2 and the addition order is fixed.

#### F14
- Original: Baselines perform poorly on multi-image tasks.
- Tightened: 25 of 90 baseline cells fall below the Random row (26 of 120 including Mantis rows); the cause, for example answer-format penalties, is not shown.

#### F15
- Original: Mantis generalizes equivalently well on held-in and held-out benchmarks.
- Tightened: The paper reports no train-test source-overlap analysis for any held-out benchmark; Mantis-Instruct trains on STAR and NExT-QA; whether MVBench's STAR-derived items share source videos with Mantis-Instruct is unverified.

#### F16
- Original: Text-layer statements on skill assignment, Multi-VQA generator, LLaVA citation, and pre-training ratio.
- Tightened: Fig 2's caption assigns Contrast-Caption to co-reference while Table 1 and Sec 2.2 assign it to Reason; Multi-VQA is attributed to GPT-4V (Sec 2.2) and to GPT-4 prompted with captions (App A.1); LLaVA is cited as Huang et al., 2016, the Visual Storytelling paper; the abstract says 200x where 140M/721K is 194x (143M/721K is 198x) and Sec 1 says 100x.

### 4.2 Confirmed reproductions

| ID | Location | Check | Axioms | Tables | Statement |
|---|---|---|---|---|---|
| C01 | Table 5 (Delta row) | claim_checks.c01 | A1, A2, A4 | T5 | All eight reported deltas equal the difference between the best Mantis variant and the best non-Mantis open model in the transcribed table. |
| C02 | Table 6 (Avg column) | claim_checks.c02 | A1, A2, A4 | T6 | All 14 reported single-image averages reproduce from their six task scores (14 of 14 rows), including the VILA-1.5 average, which includes a zero (see F09). |
| C03 | Table 7 | claim_checks.c03 | A1, A2, A4 | T7 | Both Table 7 averages and the reported +1.98 difference reproduce exactly. |
| C04 | Table 8 | claim_checks.c04 | A1, A2, A4 | T8 | All five Table 8 averages and the four step improvements (the first being 7.04 points) reproduce from the unrounded means. |
| C05 | Table 1 (rows and totals) | claim_checks.c05 | A1, A2, A4, A5, A6 | T1 | 13 of 14 multi-image rows and 3 of 3 single-image rows are consistent with their text-plus-image token totals at 576 tokens per image; the listed instance counts sum to the reported 721K. |
| C06 | Sec 3.6; Tables 5 and 13 | claim_checks.c06 | A1, A2, A4 | T5 | The average gain of Mantis-Flamingo over OpenFlamingo on the five benchmarks is 19.16 points, which the paper reports as 19.2. |
| C07 | Sec 3.5; Table 6 | claim_checks.c07 | A1, A2, A4 | T6 | Mantis-Idefics2's single-image average (65.3) is 4.0% below Idefics2's (68.0), matching the reported 4%. |

## 5. Quarantine register
### F03 (QUARANTINED)
- Blocker: Exact Idefics2 checkpoint (base vs instruct) behind Table 5: not stated in the paper.
- Blocker: Multi-image evaluation harness version and prompts for Idefics2 on MMIU, MuirBench and MVBench: not stated in the paper; per-model outputs unavailable.
### F08 (QUARANTINED)
- Blocker: Mantis training code/config: truncation or filtering rule for sequences above 8192 tokens in the 576-token variants: not stated in the paper.
- Blocker: Per-example image-count histogram for VIST in Mantis-Instruct: only subset averages appear in Table 1.
### F15 (QUARANTINED)
- Blocker: Mantis-Instruct STAR and NExT-QA image/video identifiers (expected release: TIGER-Lab/Mantis-Instruct; unverified): not in the paper; network disabled here.
- Blocker: MVBench annotation files with per-item video identifiers (expected release: OpenGVLab/MVBench; unverified): not in the paper; network disabled here.
- Blocker: Identifier normalisation rule from Mantis frame filenames to MVBench video ids: unknown until both manifests are inspected.

## 6. Limitations
- Statistical flags use an unpaired worst-case variance bound (axiom A7); per-item outputs are unavailable, so paired tests are open.
- Tightened prose is bound to checks through quoted figures, not verified token by token.
- Identifier overlap (F15) cannot establish absence of content overlap.

## 7. Package layout
```
mantis_audit_capsule/
  MANIFEST.json              sha256 of every file, PDF hash, audit-log head, counts
  layers.json                integrity chain over layers L0-L5 (see tools/layer_chain.py)
  refinement_log.json        record of the bottom-up, top-down and final bottom-up passes
  README.md                  run instructions, scope, quarantine
  verify.py                  one-command verifier (stdlib only, exact integers)
  axioms.json                L0: root axioms and definitions A1-A9
  src/data.py                L1: transcribed tables (integers; None = '-'), page anchors
  src/provenance.py          L1: transcription and page-anchor checks (needs --text)
  src/checks.py              L2: verified primitives (mutation gate G1)
  tests/tests.py             L2: golden assertions
  tests/mutation_gate.py     L2: AST mutation harness
  src/claim_checks.py        L3: one deterministic function per claim (mutation gate G2)
  src/claims_runner.py       L3: registry validation, exact renderer, figure binding
  src/trace.py               L3: static trace from claim function to primitives and data tables
  src/overlap.py             L3: F15 runnable module (mutation gate G3)
  tests/test_overlap.py      L3: synthetic-fixture tests for overlap.py
  claims.json                L3: findings F01-F16 (claim, tightened wording, labels, check, expected value, axioms, tables)
  confirmations.json         L3: reproductions C01-C07 (same schema)
  outline/OUTLINE.md         L4: this document (re-rendered and compared by verify.py)
  tools/render_outline.py    L4: renders the outline
  manuscript/manuscript.tex  L5: critique (needs tmlr.sty and tmlr.bst, not redistributed)
  manuscript/refs.bib        L5: bibliography
  manuscript/build_tables.py L5: LaTeX tables generated from data, registry, axioms and chain
  manuscript/check_manuscript.py  L5: binds every quoted figure to the registries
  tools/layer_chain.py       integrity chain and layer coverage
  tools/make_manifest.py     writes MANIFEST.json
  ledger/                    hash-chained audit log and replay
```
