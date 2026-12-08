#!/usr/bin/env python3
"""Package verifier. Stdlib only. Exact integers/Fractions; no floating-point assertions.
Usage: python verify.py [--text MANTIS_TEXT_LAYER.txt] [--pdf MANTIS.pdf] [--overlap-config CFG.json] [--skip-mutation]"""
import ast
import hashlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
for sub in ("src", "tests", "ledger", "tools", "manuscript"):
    sys.path.insert(0, os.path.join(ROOT, sub))
import check_manuscript as CM
import checks
import claim_checks as CC
import claims_runner as R
import layer_chain as LC
import ledger_replay as LR
import ml_ai_ledger as L
import mutation_gate as G
import overlap
import provenance
import render_outline
import test_overlap as TO
import tests as T
import trace as TR

ANCHORS = {0: "16378cdad06318405b414f27dbd3bbe0479e408e7aeb83e7f9881946b962570a",
           3: "689429f51fd9e15ae010e3a1ff3748f22fa709097ae9842cf50f3693191c37fe",
           4: "30f4c685bef1f6441e8ca6e322ff8d736e7aa546a9f382a266c783e60ea99ada",
           5: "147efd74457a84876bde93918b94807dd540668d12653c80b78ca38dd00e7875",
           6: "55ac5894b22c4c9c9e7b17abed9c9d0b8dde9e45f81f597c474b1635de62bcc7",
           7: "65c9452810deb3e62110b2a9954d7c8c071c66031302a0473960dad3ff5e2db9"}
PDF_SHA256 = "70b99c4d0054c46f299310b147b4d1e7f43697c5591032cb106e4db1d890ff47"
QUARANTINE_EXPECTED = ["F03", "F08", "F15"]
NEG_EXPECTED = 10


def _sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
        return json.load(fh)


def _py_files():
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        out.extend(os.path.join(d, f) for f in sorted(files) if f.endswith(".py"))
    return out


def lint_source(src):
    bad = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Constant) and isinstance(n.value, float):
            bad.append("float-literal")
        elif isinstance(n, ast.Div):
            bad.append("true-division")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "float":
            bad.append("float-call")
    return bad


def count_asserts(path):
    with open(path, encoding="utf-8") as fh:
        return sum(1 for n in ast.walk(ast.parse(fh.read())) if isinstance(n, ast.Assert))


def trace_problems(stmts, axioms):
    ids = {a["id"] for a in axioms}
    glob = {a["id"] for a in axioms if a["global"]}
    used = set()
    bad = []
    for c in stmts:
        for a in c["axioms"]:
            used.add(a)
            if a not in ids:
                bad.append(f"{c['id']}: unknown axiom {a}")
        tabs, _ = TR.trace(c["check"], ROOT)
        if tabs != sorted(c["tables"]):
            bad.append(f"{c['id']}: declared tables {c['tables']} != traced {tabs}")
    for a in sorted(ids - glob - used):
        bad.append(f"axiom {a} unused")
    return bad


def negative_controls(claims, axioms, layers):
    base = [c for c in claims if c["id"] == "F02"][0]

    def mut(**kw):
        c = json.loads(json.dumps(base))
        c.update(kw)
        return c

    res = [R.run_claim(mut(expect=dict(base["expect"], gap_hundredths_7="9113/7")), CC)["numeric"] is False,
           R.run_claim(mut(tightened=base["tightened"].replace("13.017", "13.018")), CC)["figures_bad"] == ["gap_hundredths_7"]]
    for kw in ({"tags": ["MAYBE"]}, {"falsifier": " "}, {"quarantine": {"status": "QUARANTINED", "blockers": []}}):
        try:
            R.run_claim(mut(**kw), CC)
            res.append(False)
        except R.RegistryError:
            res.append(True)
    res.append(R.run_text(claims, "") != [])
    res.append(all(lint_source(s) != [] for s in ("x = 1.5", "y = a / b", "z = float(1)")))
    res.append(trace_problems([mut(tables=["T1"])], axioms) != [])
    res.append(trace_problems([mut(axioms=["A99"])], axioms) != [])
    res.append(all(LC.sensitivity(layers)))
    return res


def run_all(opts):
    st = []

    def add(name, ok, line):
        st.append({"stage": name, "ok": ok, "line": line})

    claims, conf, axioms = _load("claims.json"), _load("confirmations.json"), _load("axioms.json")
    stmts = claims + conf
    manifest = None if opts.get("no_manifest") else _load("MANIFEST.json")

    files = _py_files()
    viol = []
    for p in files:
        with open(p, encoding="utf-8") as fh:
            viol.extend((os.path.relpath(p, ROOT), v) for v in lint_source(fh.read()))
    add("lint_exact", not viol, f"files={len(files)} violations={len(viol)}")

    if manifest is None:
        add("manifest", None, "NOT-RUN (--no-manifest)")
    else:
        cur = {}
        for d, dirs, fs in os.walk(ROOT):
            dirs[:] = sorted(x for x in dirs if x != "__pycache__")
            for f in sorted(fs):
                rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/")
                if rel != "MANIFEST.json" and not f.endswith(".pyc"):
                    cur[rel] = _sha(os.path.join(d, f))
        add("manifest", cur == manifest["files"], f"files={len(cur)}")

    layers = LC.compute(ROOT)
    cov = LC.coverage(ROOT)
    sens = LC.sensitivity(layers)
    if manifest is None:
        stored_ok = True
        head_line = "comparison skipped (--no-manifest)"
    else:
        stored = _load("layers.json")
        stored_ok = stored["layers"] == layers and stored["head"] == layers[-1]["hash"]
        head_line = f"head={layers[-1]['hash'][:16]}"
    add("layer_chain", stored_ok and not cov and all(sens), f"layers={len(layers)} {head_line} unassigned_files={len(cov)} sensitivity={sum(sens)}/{len(sens)}")

    try:
        T.run(checks)
        ok = True
    except AssertionError:
        ok = False
    add("golden_checks", ok, f"assert_statements={count_asserts(os.path.join(ROOT, 'tests', 'tests.py'))}")

    res = [R.run_claim(c, CC) for c in stmts]
    want = [f"F{n:02d}" for n in range(1, 17)] + [f"C{n:02d}" for n in range(1, 8)]
    add("claim_registry", [c["id"] for c in stmts] == want and all(r["numeric"] for r in res),
        f"numeric={sum(1 for r in res if r['numeric'])}/{len(res)}")
    nfig = sum(len(c["figures"]) for c in stmts)
    add("figure_binding", all(not r["figures_bad"] for r in res), f"figures={nfig - sum(len(r['figures_bad']) for r in res)}/{nfig}")
    tp = trace_problems(stmts, axioms)
    add("axiom_trace", not tp, f"statements={len(stmts)} problems={len(tp)}")
    with open(os.path.join(ROOT, "outline", "OUTLINE.md"), encoding="utf-8") as fh:
        add("outline_binding", fh.read() == render_outline.render(claims, conf, axioms), "OUTLINE.md == render(registries, axioms)")
    with open(os.path.join(ROOT, "manuscript", "manuscript.tex"), encoding="utf-8") as fh:
        mb, mt, me = CM.check(fh.read(), stmts)
    add("manuscript_binding", not me, f"figures={mb}/{mt} errors={len(me)}")
    nc = negative_controls(claims, axioms, layers)
    add("negative_controls", len(nc) == NEG_EXPECTED and all(nc), f"{sum(nc)}/{len(nc)}")
    try:
        TO.run_tests(overlap)
        ok = True
    except AssertionError:
        ok = False
    add("overlap_selftest", ok, f"assert_statements={count_asserts(os.path.join(ROOT, 'tests', 'test_overlap.py'))} (synthetic fixtures)")

    if opts.get("skip_mutation"):
        add("mutation_gates", None, "NOT-RUN (--skip-mutation)")
    else:
        g = [G.gate(os.path.join(ROOT, "src", "checks.py"), lambda m: T.run(m)),
             G.gate(os.path.join(ROOT, "src", "claim_checks.py"), lambda m: R.run_registry(stmts, m)),
             G.gate(os.path.join(ROOT, "src", "overlap.py"), lambda m: TO.run_tests(m))]
        add("mutation_gates", all(k == t for k, t, _ in g), " ".join(f"G{i + 1}={k}/{t}" for i, (k, t, _) in enumerate(g)))

    try:
        led, recs = LR.replay(os.path.join(ROOT, "ledger", "csl_log.jsonl"))
        h = led.history
        anch = all(h[k].state_hash == v for k, v in ANCHORS.items() if k < len(h)) and len(h) > 7
        rep = LR.cycle_report(led, recs, 5)
        d5 = (rep["registers_after"]["friction_loss_wad"] - rep["registers_before"]["friction_loss_wad"] == L.WAD_ONE // 10
              and rep["chain_continuity"] and rep["hash_recomputed_matches"] and rep["prev_hash"] == ANCHORS[4])
        head_ok = manifest is None or (led.current.state_hash == manifest["ledger_head"] and led.current.cycle_count == manifest["ledger_cycles"])
        add("audit_log_replay", anch and d5 and head_ok, f"entries={led.current.cycle_count} head={led.current.state_hash[:16]}")
    except Exception as e:
        add("audit_log_replay", False, f"{type(e).__name__}: {e}")

    if opts.get("pdf"):
        add("pdf_hash", _sha(opts["pdf"]) == PDF_SHA256, "sha256 compared to anchor")
    else:
        add("pdf_hash", None, "NOT-RUN (--pdf not supplied)")
    if opts.get("text"):
        with open(opts["text"], encoding="utf-8", errors="replace") as fh:
            txt = fh.read()
        rows, total, miss, t1 = provenance.check_transcription(txt)
        add("transcription", rows == total and not miss and not t1, f"rows={rows}/{total} missing_tokens={len(miss)} table1_missing={len(t1)}")
        ncap, badcap = provenance.check_pages(txt)
        add("page_anchors", not badcap, f"captions={ncap - len(badcap)}/{ncap}")
        failed = R.run_text(claims, txt)
        ntc = sum(len(c.get("text_checks", [])) for c in claims)
        add("text_layer_claims", not failed, f"patterns={ntc - len(failed)}/{ntc}")
    else:
        add("transcription", None, "NOT-RUN (--text not supplied)")
        add("page_anchors", None, "NOT-RUN (--text not supplied)")
        add("text_layer_claims", None, "NOT-RUN (--text not supplied); text portions of F07, F16 unverified in this run")

    q = [c for c in claims if c["quarantine"]]
    add("quarantine", [c["id"] for c in q] == QUARANTINE_EXPECTED and all(c["quarantine"]["blockers"] for c in q),
        "quarantined=" + ",".join(c["id"] for c in q))
    if opts.get("overlap_config"):
        try:
            with open(opts["overlap_config"], encoding="utf-8") as fh:
                cfgd = json.load(fh)
            opts["_overlap_report"] = overlap.report_json(cfgd, overlap._read_file)
            add("overlap_real", True, "EXECUTED; no audit-log entry recorded by verify.py")
        except Exception as e:
            add("overlap_real", False, f"{type(e).__name__}: {e}")
    else:
        add("overlap_real", None, "NOT-RUN (no manifests; F15 stays QUARANTINED)")
    return st, claims


def main(argv):
    opts = {}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("--text", "--pdf", "--overlap-config"):
            opts[a[2:].replace("-", "_")] = argv[i + 1]
            i += 2
        elif a in ("--skip-mutation", "--no-manifest"):
            opts[a[2:].replace("-", "_")] = True
            i += 1
        else:
            raise SystemExit(f"unknown argument {a}")
    t0 = time.time()
    st, claims = run_all(opts)
    print("PACKAGE-VERIFY")
    for s in st:
        tag = "PASS" if s["ok"] is True else ("FAIL" if s["ok"] is False else "SKIP")
        print(f"{tag:4} {s['stage']}: {s['line']}")
    for c in claims:
        if c["quarantine"]:
            print(f"QUARANTINED {c['id']}")
            for b in c["quarantine"]["blockers"]:
                print(f"  blocker: {b}")
    if "_overlap_report" in opts:
        print(opts["_overlap_report"])
    bad = [s["stage"] for s in st if s["ok"] is False]
    print("RESULT: " + ("PASS" if not bad else "FAIL " + ",".join(bad)))
    sys.stderr.write(f"runtime_ms={int((time.time() - t0) * 1000)}\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
