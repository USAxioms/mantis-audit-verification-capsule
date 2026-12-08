import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "ledger"))
import ledger_replay as LR

PDF_SHA256 = "70b99c4d0054c46f299310b147b4d1e7f43697c5591032cb106e4db1d890ff47"


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def collect(root):
    out = {}
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
            if rel != "MANIFEST.json" and not f.endswith(".pyc"):
                out[rel] = sha(os.path.join(d, f))
    return out


def build(root):
    led, recs = LR.replay(os.path.join(root, "ledger", "csl_log.jsonl"))
    m = {"capsule": "mantis_audit_capsule", "pdf_sha256": PDF_SHA256, "files": collect(root),
         "ledger_cycles": led.current.cycle_count, "ledger_head": led.current.state_hash,
         "ledger_genesis": led.history[0].state_hash}
    with open(os.path.join(root, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(m, fh, indent=1, sort_keys=True)
    return m


if __name__ == "__main__":
    build(ROOT)
