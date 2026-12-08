"""Generates the LaTeX tables of manuscript.tex from the package data, registries, axioms, integrity chain and audit log.
Usage: python build_tables.py OUTPUT_DIR"""
import json
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("src", "ledger"):
    sys.path.insert(0, os.path.join(ROOT, sub))
import checks as C
import claims_runner as R
import data as D
import ledger_replay as LR
import ml_ai_ledger as L

SPECIAL = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
PHASES = {"bootstrap": "log initialization", "scope_provenance_gate": "scope and provenance check",
          "decomposition_assumption_audit": "decomposition and assumption audit", "falsification_mutation_gate": "falsification and mutation checks",
          "r3_closure": "closure review", "capsule_build_verification": "package build and verification",
          "manuscript_tmlr_critique": "manuscript and package v1.1",
          "layered_traceability_revision": "traceability revision and package v1.2"}


TABLE_ENTRIES = 7


def esc(s):
    return "".join(SPECIAL.get(ch, ch) for ch in s)


def num(v, places=2):
    return R.render(v, 2, places, False).replace("-", "$-$")


def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
        return json.load(fh)


def write(out, name, text):
    with open(os.path.join(out, name), "w", encoding="utf-8") as fh:
        fh.write(text)


def tab_gpt():
    mantis, _ = C.groups()
    rows = []
    for c, bench in enumerate(D.T5_COLS):
        g = D.T5["GPT-4V/o"][c]
        b, name = C.best(mantis, c)
        rows.append(f"{esc(bench)} & {D.T4_N[c]} & {num(g)} & {num(b)} ({esc(name.replace('Mantis-', ''))}) & {num(g - b)} & {'yes' if g > b else 'no'} \\\\")
    return ("\\begin{tabular}{lrrrrc}\n\\toprule\nBenchmark & $n$ & GPT-4V/o & Best Mantis & Gap (GPT $-$ Mantis) & GPT higher \\\\\n\\midrule\n"
            + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def tab_stat():
    flags = C.sig_flags(D.T5_DELTA_REPORTED, D.T4_N)
    rows = [f"{esc(b)} & {D.T4_N[i]} & {num(D.T5_DELTA_REPORTED[i])} & {num(C.min_detectable(D.T4_N[i]))} & {'passes' if flags[i] else 'fails'} \\\\"
            for i, b in enumerate(D.T5_COLS)]
    return ("\\begin{tabular}{lrrrl}\n\\toprule\nBenchmark & $n$ & Reported $\\Delta$ & Smallest detectable $\\Delta$ & 95\\% screen \\\\\n\\midrule\n"
            + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def tab_axioms(axioms):
    rows = [f"{a['id']} & {esc(a['kind'])} & {esc(a['statement'])} \\\\[2pt]" for a in axioms]
    return ("\\small\\begin{tabular}{@{}l l p{10.2cm}@{}}\n\\toprule\nID & Kind & Statement \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def tab_findings(claims):
    rows = [f"{c['id']} & {esc(c['location'])} & {esc(', '.join(c['tags']))} & {esc(', '.join(c['axioms']))} & {esc(', '.join(c['tables']) or '-')} \\\\" for c in claims]
    hd = "\\toprule\nID & Location in Mantis & Evidence labels & Axioms & Tables \\\\\n\\midrule\n"
    return ("{\\small\n\\begin{longtable}{@{}l p{4.4cm} p{4.4cm} l l@{}}\n\\caption{Findings with evidence labels, root axioms and data tables traced from each check.}\\label{tab:findings}\\\\\n"
            + hd + "\\endfirsthead\n" + hd + "\\endhead\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{longtable}\n}\n")


def tab_conf(conf):
    rows = [f"{c['id']} & {esc(c['location'])} & {esc(c['tightened'])} & {esc(', '.join(c['axioms']))} \\\\[3pt]" for c in conf]
    hd = "\\toprule\nID & Location in Mantis & Reproduced statement & Axioms \\\\\n\\midrule\n"
    return ("{\\small\n\\begin{longtable}{@{}l p{3.0cm} p{8.0cm} l@{}}\n\\caption{Statements of the audited paper that reproduce exactly.}\\label{tab:conf}\\\\\n"
            + hd + "\\endfirsthead\n" + hd + "\\endhead\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{longtable}\n}\n")


def tab_wording(claims):
    rows = [f"{c['id']} & {esc(c['claim'])} & {esc(c['tightened'])} \\\\[3pt]" for c in claims]
    hd = "\\toprule\nID & Original claim (paraphrased) & Tightened specification \\\\\n\\midrule\n"
    return ("{\\small\n\\begin{longtable}{@{}l p{4.2cm} p{8.6cm}@{}}\n\\caption{Original claims and tightened specifications (table, figure and section numbers refer to the audited paper).}\\label{tab:wording}\\\\\n"
            + hd + "\\endfirsthead\n" + hd + "\\endhead\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{longtable}\n}\n")


def tab_layers():
    layers = load("layers.json")["layers"]
    rows = [f"{ly['id']} & {esc(ly['name'])} & {len(ly['files'])} & \\texttt{{{ly['hash'][:16]}}} \\\\" for ly in layers[:5]]
    return ("\\begin{tabular}{llrc}\n\\toprule\nLayer & Content & Files & Chain hash (16 hex) \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def tab_log():
    led, recs = LR.replay(os.path.join(ROOT, "ledger", "csl_log.jsonl"))
    rows = []
    for s in led.history[1:TABLE_ENTRIES + 1]:
        r = s.registers
        rows.append(f"{s.cycle_count} & {esc(PHASES[recs[s.cycle_count - 1]['phase']])} & \\texttt{{{s.state_hash[:16]}}} & {L.wad_str(r['epistemic_score_wad'])[:6]} & {L.wad_str(r['net_output_wad'])[:3]} \\\\")
    return ("\\begin{tabular}{rlccc}\n\\toprule\nEntry & Phase & Entry hash (16 hex) & Verified fraction & Remaining budget \\\\\n\\midrule\n"
            + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def app_expect(claims, conf):
    parts = []
    for c in claims + conf:
        body = textwrap.fill(json.dumps(c["expect"], sort_keys=True), width=84, break_long_words=False)
        parts.append(f"\\paragraph{{{c['id']}.}} \\texttt{{claim\\_checks.{c['check']}}} returns\n\\begin{{verbatim}}\n{body}\n\\end{{verbatim}}\n")
    return "".join(parts)


def main(out):
    claims, conf, axioms = load("claims.json"), load("confirmations.json"), load("axioms.json")
    for name, text in (("tab_gpt.tex", tab_gpt()), ("tab_stat.tex", tab_stat()), ("tab_axioms.tex", tab_axioms(axioms)),
                       ("tab_findings.tex", tab_findings(claims)), ("tab_conf.tex", tab_conf(conf)), ("tab_wording.tex", tab_wording(claims)),
                       ("tab_layers.tex", tab_layers()), ("tab_log.tex", tab_log()), ("app_expect.tex", app_expect(claims, conf))):
        write(out, name, text)


if __name__ == "__main__":
    main(sys.argv[1])
