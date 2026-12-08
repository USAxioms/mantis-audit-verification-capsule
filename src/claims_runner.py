import json
import re
from fractions import Fraction as F
import checks as C

TAGS = ("VERIFIED-CODE", "DERIVED-ALGEBRA", "CONFIRMED-ERROR", "CONFIRMED-SCOPE-LIMIT",
        "INFERENCE-ONLY", "OPEN-CHECK", "UNVERIFIED-EXTERNAL")
REQ = ("id", "location", "claim", "tightened", "tags", "check", "expect", "falsifier", "figures", "quarantine", "axioms", "tables")


class RegistryError(Exception):
    pass


def parse(v):
    if isinstance(v, str):
        n, d = v.split("/")
        return F(int(n), int(d))
    return F(v)


def render(v, scale, places, group):
    x = parse(v) * F(1, 10 ** scale)
    y = C.half_up(abs(x) * 10 ** places)
    digits = str(y)
    if places == 0:
        body = format(y, ",") if group else digits
    else:
        digits = digits.rjust(places + 1, "0")
        body = digits[:-places] + "." + digits[-places:]
    return ("-" if x < 0 else "") + body


def lookup(obj, path):
    for part in path.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def validate(c):
    for k in REQ:
        if k not in c:
            raise RegistryError(f"{c.get('id', '?')}: missing '{k}'")
    if not c["tags"] or any(t not in TAGS for t in c["tags"]):
        raise RegistryError(f"{c['id']}: invalid tag set")
    for k in ("location", "claim", "tightened", "falsifier", "check"):
        if not c[k].strip():
            raise RegistryError(f"{c['id']}: empty '{k}'")
    if not c["axioms"]:
        raise RegistryError(f"{c['id']}: no axioms listed")
    q = c["quarantine"]
    if q is not None:
        if not q.get("blockers"):
            raise RegistryError(f"{c['id']}: quarantine without blockers")
        if "OPEN-CHECK" not in c["tags"] and "UNVERIFIED-EXTERNAL" not in c["tags"]:
            raise RegistryError(f"{c['id']}: quarantine requires an open/external tag")


def run_claim(c, mod):
    validate(c)
    out = mod.canon(getattr(mod, c["check"])())
    numeric = json.dumps(out, sort_keys=True) == json.dumps(c["expect"], sort_keys=True)
    bad = []
    for f in c["figures"]:
        r = render(lookup(out, f["path"]), f["scale"], f["places"], f.get("group", False))
        if r != f["text"] or f["text"] not in c["tightened"]:
            bad.append(f["path"])
    return {"id": c["id"], "numeric": numeric, "figures_bad": bad}


def run_registry(claims, mod):
    for c in claims:
        r = run_claim(c, mod)
        if not r["numeric"] or r["figures_bad"]:
            raise AssertionError(r)


def run_text(claims, text):
    norm = re.sub(r"\s+", " ", text)
    failed = []
    for c in claims:
        for tc in c.get("text_checks", []):
            if re.search(tc["regex"], norm, re.S) is None:
                failed.append(tc["id"])
    return failed
