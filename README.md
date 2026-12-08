# Mantis audit package (v1.2)

Reproduces the verified table checks for the audit of "Mantis: Interleaved Multi-Image Instruction Tuning" (TMLR 11/2024): findings F01-F16, reproductions C01-C07, nine root axioms, and the manuscript sources.

Run (Python 3.10+, standard library only):

    python verify.py                                   # offline: lint, manifest, layer chain, goldens, registries, figures, axiom trace, outline, manuscript binding, negative controls, overlap fixtures, mutation gates, audit-log replay
    python verify.py --text mantis_text_layer.txt      # adds transcription (36/36 rows), page anchors (7/7 captions) and text-layer patterns
    python verify.py --pdf Mantis.pdf                  # adds the PDF sha-256 check
    python verify.py --overlap-config cfg.json         # F15: real manifests (see src/overlap.py for required keys)

Text layer: pdftotext -layout Mantis.pdf mantis_text_layer.txt (the PDF and its text are not redistributed).

Layers (tools/layer_chain.py, layers.json): L0 axioms; L1 data and provenance; L2 primitives; L3 claim bindings; L4 findings text; L5 manuscript. Each layer hash includes the hash beneath it. refinement_log.json records the bottom-up, top-down and final bottom-up passes with the chain head after each step.

Quarantined (not verified here): F03, F08, F15; blockers are printed by verify.py. F14's cause statement is inference-only; its counts are verified.

Manuscript: build tables with `python manuscript/build_tables.py BUILD_DIR`, check with `python manuscript/check_manuscript.py manuscript/manuscript.tex BUILD_DIR`, then copy manuscript.tex, refs.bib, tmlr.sty, tmlr.bst into BUILD_DIR and run pdflatex, bibtex, pdflatex, pdflatex. The released PDF was built without the lmodern package (Times fallback); rebuild with a full TeX Live for canonical TMLR typography. PDF output is not byte-reproducible, so its sha-256 is recorded in the audit log, not the manifest.

Ledger module: a rebuilt subset (core, ML/AI validation, neutral-genesis instantiate). No fixture in tests/test_overlap.py is data about MVBench or Mantis-Instruct.
