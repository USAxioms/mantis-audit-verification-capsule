import json
import os

STATIC_TREE = """mantis_audit_capsule/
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
"""


def render(claims, conf, axioms):
    L = []
    L.append("# Manuscript outline: audit of \"Mantis: Interleaved Multi-Image Instruction Tuning\" (TMLR 11/2024)")
    L.append("")
    L.append("## 1. Scope, provenance, quarantine")
    L.append("- Target: 22-page PDF, sha256 recorded in MANIFEST.json; the PDF is not redistributed.")
    L.append("- Inspected: text layer, Tables 1 and 4-8 and 13. Not inspected: Figures 1-3 (page images).")
    L.append("- Quarantined (open or external): " + ", ".join(c["id"] for c in claims if c["quarantine"]) + " (Section 5).")
    L.append("")
    L.append("## 2. Root axioms")
    for a in axioms:
        L.append(f"- {a['id']} ({a['kind']}{', global' if a['global'] else ''}): {a['statement']}")
    L.append("")
    L.append("## 3. Method")
    L.append("- Exact integers and Fractions only; no floating-point literals, true division or float() (lint stage).")
    L.append("- Layers L0-L5 (axioms, data, primitives, claim bindings, findings text, manuscript) are linked by a hash chain in which each layer's hash includes the hash of the layer beneath it.")
    L.append("- Each statement names one check function, one expected value, the axioms it relies on and the data tables it reads; the verifier recomputes the table list from the call graph and compares it with the declared list.")
    L.append("- Figures quoted in the tightened wording are re-rendered from the check output and must appear verbatim.")
    L.append("- Gates: golden assertions, three AST mutation gates (checks.py, claim_checks.py, overlap.py), ten negative controls, audit-log replay with hash anchors.")
    L.append("")
    L.append("## 4. Statements bound to checks")
    L.append("")
    L.append("### 4.1 Findings")
    L.append("")
    L.append("| ID | Location | Labels | Check | Axioms | Tables | Falsification criterion |")
    L.append("|---|---|---|---|---|---|---|")
    for c in claims:
        L.append(f"| {c['id']} | {c['location']} | {', '.join(c['tags'])} | claim_checks.{c['check']} | {', '.join(c['axioms'])} | {', '.join(c['tables']) or '-'} | {c['falsifier']} |")
    L.append("")
    for c in claims:
        L.append(f"#### {c['id']}")
        L.append(f"- Original: {c['claim']}")
        L.append(f"- Tightened: {c['tightened']}")
        L.append("")
    L.append("### 4.2 Confirmed reproductions")
    L.append("")
    L.append("| ID | Location | Check | Axioms | Tables | Statement |")
    L.append("|---|---|---|---|---|---|")
    for c in conf:
        L.append(f"| {c['id']} | {c['location']} | claim_checks.{c['check']} | {', '.join(c['axioms'])} | {', '.join(c['tables'])} | {c['tightened']} |")
    L.append("")
    L.append("## 5. Quarantine register")
    for c in claims:
        if c["quarantine"]:
            L.append(f"### {c['id']} ({c['quarantine']['status']})")
            for b in c["quarantine"]["blockers"]:
                L.append(f"- Blocker: {b}")
    L.append("")
    L.append("## 6. Limitations")
    L.append("- Statistical flags use an unpaired worst-case variance bound (axiom A7); per-item outputs are unavailable, so paired tests are open.")
    L.append("- Tightened prose is bound to checks through quoted figures, not verified token by token.")
    L.append("- Identifier overlap (F15) cannot establish absence of content overlap.")
    L.append("")
    L.append("## 7. Package layout")
    L.append("```")
    L.append(STATIC_TREE.rstrip("\n"))
    L.append("```")
    return "\n".join(L) + "\n"


def main(root):
    def load(name):
        with open(os.path.join(root, name), encoding="utf-8") as fh:
            return json.load(fh)
    with open(os.path.join(root, "outline", "OUTLINE.md"), "w", encoding="utf-8") as fh:
        fh.write(render(load("claims.json"), load("confirmations.json"), load("axioms.json")))
