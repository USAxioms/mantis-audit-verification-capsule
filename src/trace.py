"""Static downward trace: claim function -> checks.py primitives -> data tables (AST call graph)."""
import ast
import os

TABLE_OF = {"T1": "T1", "T1S": "T1", "T1_REPORTED_TOTAL": "T1", "T1S_REPORTED_TOTAL": "T1", "T4_N": "T4",
            "T5": "T5", "T5_COLS": "T5", "T5_DELTA_REPORTED": "T5", "T6": "T6", "T7_A": "T7", "T7_B": "T7", "T7_N": "T7",
            "T7_A_AVG": "T7", "T7_B_AVG": "T7", "T8": "T8", "T8_AVG": "T8", "T8_DELTA": "T8", "T13": "T13",
            "T13_AVG": "T13", "T13_DELTA_AVG": "T13"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(path):
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    return {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}


def _refs(fn, alias):
    attrs, names, prefixed = set(), set(), set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
            if n.value.id == "D":
                attrs.add(n.attr)
            elif n.value.id == alias:
                prefixed.add(n.attr)
        elif isinstance(n, ast.Name):
            names.add(n.id)
    return attrs, names, prefixed


def trace(check, root=ROOT):
    cc = _load(os.path.join(root, "src", "claim_checks.py"))
    ck = _load(os.path.join(root, "src", "checks.py"))
    seen, data, prims = set(), set(), set()
    stack = [("cc", check)]
    while stack:
        kind, name = stack.pop()
        table = cc if kind == "cc" else ck
        if (kind, name) in seen or name not in table:
            continue
        seen.add((kind, name))
        attrs, names, pref = _refs(table[name], "C" if kind == "cc" else "?")
        data |= attrs
        stack += [(kind, x) for x in names if x in table]
        if kind == "cc":
            stack += [("ck", x) for x in pref if x in ck]
    prims = sorted(n for k, n in seen if k == "ck")
    return sorted({TABLE_OF[a] for a in data}), prims
