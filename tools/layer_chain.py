"""Layered integrity chain. H_k = sha256(H_{k-1} + newline + sorted 'path sha256' lines of layer k); H_-1 = 64 zeros.
Changing any file in layer k changes H_k and every later hash, and leaves earlier hashes unchanged."""
import hashlib
import json
import os
import sys

GENESIS = "0" * 64
LAYERS = [
    ("L0", "root axioms and definitions", ["axioms.json"]),
    ("L1", "source data and provenance", ["src/data.py", "src/provenance.py"]),
    ("L2", "verified primitives", ["src/checks.py", "tests/tests.py", "tests/mutation_gate.py"]),
    ("L3", "claim bindings and tooling", ["src/claim_checks.py", "src/claims_runner.py", "src/trace.py", "src/overlap.py",
                                          "tests/test_overlap.py", "claims.json", "confirmations.json"]),
    ("L4", "findings text", ["outline/OUTLINE.md", "tools/render_outline.py"]),
    ("L5", "manuscript", ["manuscript/manuscript.tex", "manuscript/refs.bib", "manuscript/build_tables.py",
                          "manuscript/check_manuscript.py", "README.md"]),
]
INFRA_FILES = {"verify.py", "MANIFEST.json", "layers.json", "refinement_log.json", "tools/layer_chain.py", "tools/make_manifest.py"}
INFRA_PREFIX = ("ledger/",)


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def link(prev, hashes):
    payload = prev + "\n" + "\n".join(f"{p} {h}" for p, h in sorted(hashes.items()))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def compute(root, strict=True):
    layers = []
    prev = GENESIS
    for lid, name, files in LAYERS:
        hashes = {}
        for rel in files:
            p = os.path.join(root, rel)
            if os.path.exists(p):
                hashes[rel] = _sha(p)
            elif strict:
                raise FileNotFoundError(rel)
        head = link(prev, hashes)
        layers.append({"id": lid, "name": name, "files": hashes, "hash": head})
        prev = head
    return layers


def coverage(root):
    assigned = {f for _, _, fs in LAYERS for f in fs}
    missing = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
            if f.endswith(".pyc") or rel in assigned or rel in INFRA_FILES or rel.startswith(INFRA_PREFIX):
                continue
            missing.append(rel)
    return missing


def sensitivity(layers):
    ok = []
    for k in range(len(layers)):
        prev = GENESIS
        heads = []
        for j, ly in enumerate(layers):
            files = dict(ly["files"])
            if j == k:
                first = sorted(files)[0]
                files[first] = hashlib.sha256(b"perturbed").hexdigest()
            prev = link(prev, files)
            heads.append(prev)
        same_below = all(heads[j] == layers[j]["hash"] for j in range(k))
        changed_above = all(heads[j] != layers[j]["hash"] for j in range(k, len(layers)))
        ok.append(same_below and changed_above)
    return ok


def write(root):
    layers = compute(root)
    with open(os.path.join(root, "layers.json"), "w", encoding="utf-8") as fh:
        json.dump({"layers": layers, "head": layers[-1]["hash"]}, fh, indent=1, sort_keys=True)
    return layers


def log_step(root, direction, layer, note):
    path = os.path.join(root, "refinement_log.json")
    log = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    head = compute(root, strict=False)[-1]["hash"]
    log.append({"seq": len(log) + 1, "direction": direction, "layer": layer, "note": note, "head": head})
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=1, sort_keys=True)
    return head


if __name__ == "__main__":
    write(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
