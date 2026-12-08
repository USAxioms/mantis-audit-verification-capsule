"""Binds every \\V{Fxx|Cxx}{figure} in manuscript.tex to the registries, checks coverage, and rejects process jargon.
Usage: python check_manuscript.py MANUSCRIPT.tex [BUILD_DIR]"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORBIDDEN = r"R\^?3|ontolog|recursi|omnidirection|multifractal|bilateral|bidirection|quantum|meta-temporal|amplif|spiral|ledger|falsifier"


def check(tex, claims, extra_text=""):
    errors = []
    figs = {c["id"]: {f["text"] for f in c["figures"]} for c in claims}
    found = re.findall(r"\\V\{([FC]\d\d)\}\{([^{}]*)\}", tex)
    bound = 0
    for cid, raw in found:
        text = raw.replace("$-$", "-")
        if cid not in figs or text not in figs[cid]:
            errors.append(f"unbound figure {cid} {raw}")
        else:
            bound += 1
    for c in claims:
        if re.search(re.escape(c["id"]), tex) is None:
            errors.append(f"statement {c['id']} not mentioned")
        if c["quarantine"]:
            ok = any(re.search("quarantin", tex[max(0, m.start() - 600):m.end() + 600], re.I) for m in re.finditer(c["id"], tex))
            if not ok:
                errors.append(f"{c['id']} quarantine not stated near mention")
    for m in re.finditer(FORBIDDEN, tex + "\n" + extra_text, re.I):
        errors.append(f"forbidden term '{m.group(0)}'")
    return bound, len(found), errors


def main(path, build_dir=None):
    def load(name):
        with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
            return json.load(fh)
    with open(path, encoding="utf-8") as fh:
        tex = fh.read()
    extra = ""
    if build_dir:
        for f in sorted(os.listdir(build_dir)):
            if f.startswith(("tab_", "app_")) and f.endswith(".tex"):
                with open(os.path.join(build_dir, f), encoding="utf-8") as fh:
                    extra += fh.read()
    bound, total, errors = check(tex, load("claims.json") + load("confirmations.json"), extra)
    print(f"bound_figures={bound}/{total} errors={len(errors)}")
    for e in errors:
        print("ERROR", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
